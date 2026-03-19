"""Products API: CRUD for manager, public list/detail for catalog."""

from fastapi import APIRouter, File, HTTPException, Request, Depends, UploadFile
from fastapi.responses import RedirectResponse
from pydantic import BaseModel

from aiogram.types import BufferedInputFile

from src.app_context import get_repositories
from src.core.models.product import ProductCreate, ProductUpdate, ProductPhotoCreate
from src.web.auth import require_manager

router = APIRouter()


# --- Public endpoints ---


@router.get("")
async def list_products(active_only: bool = True):
    """List products for catalog. active_only=True by default."""
    async with get_repositories() as repos:
        products = await repos["product"].get_all_with_photos(active_only=active_only)
    return [
        {
            "id": p.id,
            "name": p.name,
            "description": p.description,
            "price": p.price,
            "characteristics": p.characteristics,
            "is_active": p.is_active,
            "photos": [{"id": ph.id, "file_id": ph.file_id, "sort_order": ph.sort_order} for ph in p.photos],
        }
        for p in products
    ]


@router.get("/manager-check")
async def manager_check(_telegram_id: int = Depends(require_manager)):
    """Verify manager access. Returns 403 if not manager."""
    return {"ok": True}


@router.post("/upload-photo")
async def upload_product_photo(
    file: UploadFile = File(...),
    telegram_id: int = Depends(require_manager),
    request: Request = None,
):
    """Upload photo file, send to Telegram, return file_id for product."""
    if not file.content_type or not file.content_type.startswith("image/"):
        ext = (file.filename or "").lower().split(".")[-1]
        if ext not in ("jpg", "jpeg", "png", "webp", "gif"):
            raise HTTPException(400, "Только изображения (jpg, png, webp)")
    contents = await file.read()
    if len(contents) > 10 * 1024 * 1024:
        raise HTTPException(400, "Файл слишком большой (макс. 10 МБ)")
    bot = getattr(request.app.state, "bot", None)
    if not bot:
        raise HTTPException(503, "Сервис недоступен")
    filename = file.filename or "photo.jpg"
    if not filename.lower().endswith((".jpg", ".jpeg", ".png", ".webp", ".gif")):
        filename = "photo.jpg"
    try:
        buffered = BufferedInputFile(file=contents, filename=filename)
        msg = await bot.send_photo(chat_id=telegram_id, photo=buffered)
        file_id = msg.photo[-1].file_id
    except Exception as e:
        raise HTTPException(400, f"Не удалось загрузить фото: {e}")
    return {"file_id": file_id}


@router.get("/{product_id}")
async def get_product(product_id: int):
    """Get product detail with photos."""
    async with get_repositories() as repos:
        product = await repos["product"].get_by_id_with_photos(product_id)
    if not product:
        raise HTTPException(404, "Товар не найден")
    return {
        "id": product.id,
        "name": product.name,
        "description": product.description,
        "price": product.price,
        "characteristics": product.characteristics,
        "is_active": product.is_active,
        "photos": [
            {"id": ph.id, "file_id": ph.file_id, "sort_order": ph.sort_order}
            for ph in product.photos
        ],
    }


@router.get("/{product_id}/photos/{photo_id}")
async def get_product_photo(product_id: int, photo_id: int, request: Request):
    """Redirect to Telegram file URL for product photo."""
    async with get_repositories() as repos:
        product = await repos["product"].get_by_id_with_photos(product_id)
    if not product:
        raise HTTPException(404, "Товар не найден")
    photo = next((p for p in product.photos if p.id == photo_id), None)
    if not photo:
        raise HTTPException(404, "Фото не найдено")
    bot = getattr(request.app.state, "bot", None)
    if not bot:
        raise HTTPException(503, "Сервис недоступен")
    try:
        file = await bot.get_file(photo.file_id)
        if not file.file_path:
            raise HTTPException(404, "Фото не найдено")
        url = f"https://api.telegram.org/file/bot{bot.token}/{file.file_path}"
        return RedirectResponse(url=url)
    except Exception:
        raise HTTPException(404, "Фото не найдено")


# --- Manager-only endpoints ---


class ManagerProductCreate(BaseModel):
    name: str
    description: str | None = None
    price: int
    characteristics: dict | None = None
    is_active: bool = True


class ManagerProductUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    price: int | None = None
    characteristics: dict | None = None
    is_active: bool | None = None


class AddPhotoRequest(BaseModel):
    file_id: str
    sort_order: int = 0


@router.post("", status_code=201)
async def create_product(
    req: ManagerProductCreate,
    _telegram_id: int = Depends(require_manager),
):
    async with get_repositories() as repos:
        product = await repos["product"].create(
            ProductCreate(
                name=req.name,
                description=req.description,
                price=req.price,
                characteristics=req.characteristics or {},
                is_active=req.is_active,
            )
        )
    return {"id": product.id, "success": True}


class ReorderPhotosRequest(BaseModel):
    photo_ids: list[int]


@router.put("/{product_id}")
async def update_product(
    product_id: int,
    req: ManagerProductUpdate,
    _telegram_id: int = Depends(require_manager),
):
    async with get_repositories() as repos:
        product = await repos["product"].update(
            product_id,
            ProductUpdate(**req.model_dump(exclude_unset=True)),
        )
    if not product:
        raise HTTPException(404, "Товар не найден")
    return {"success": True}


@router.patch("/{product_id}")
async def patch_product(
    product_id: int,
    req: ManagerProductUpdate,
    _telegram_id: int = Depends(require_manager),
):
    """Partial update (e.g. is_active only)."""
    async with get_repositories() as repos:
        product = await repos["product"].update(
            product_id,
            ProductUpdate(**req.model_dump(exclude_unset=True)),
        )
    if not product:
        raise HTTPException(404, "Товар не найден")
    return {"success": True}


@router.put("/{product_id}/photos/reorder")
async def reorder_product_photos(
    product_id: int,
    req: ReorderPhotosRequest,
    _telegram_id: int = Depends(require_manager),
):
    async with get_repositories() as repos:
        product = await repos["product"].get_by_id_with_photos(product_id)
        if not product:
            raise HTTPException(404, "Товар не найден")
        await repos["product"].reorder_photos(product_id, req.photo_ids)
    return {"success": True}


@router.delete("/{product_id}")
async def delete_product(
    product_id: int,
    _telegram_id: int = Depends(require_manager),
):
    async with get_repositories() as repos:
        ok = await repos["product"].delete(product_id)
    if not ok:
        raise HTTPException(404, "Товар не найден")
    return {"success": True}


@router.post("/{product_id}/photos", status_code=201)
async def add_product_photo(
    product_id: int,
    req: AddPhotoRequest,
    _telegram_id: int = Depends(require_manager),
):
    async with get_repositories() as repos:
        product = await repos["product"].get_by_id(product_id)
        if not product:
            raise HTTPException(404, "Товар не найден")
        photo = await repos["product"].add_photo(
            ProductPhotoCreate(
                product_id=product_id,
                file_id=req.file_id,
                sort_order=req.sort_order,
            )
        )
    return {"id": photo.id, "success": True}


@router.delete("/{product_id}/photos/{photo_id}")
async def delete_product_photo(
    product_id: int,
    photo_id: int,
    _telegram_id: int = Depends(require_manager),
):
    async with get_repositories() as repos:
        product = await repos["product"].get_by_id_with_photos(product_id)
        if not product:
            raise HTTPException(404, "Товар не найден")
        photo = next((p for p in product.photos if p.id == photo_id), None)
        if not photo:
            raise HTTPException(404, "Фото не найдено")
        ok = await repos["product"].delete_photo(photo_id)
    if not ok:
        raise HTTPException(404, "Фото не найдено")
    return {"success": True}
