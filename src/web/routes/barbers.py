from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import RedirectResponse

from src.app_context import get_repositories

router = APIRouter()


@router.get("/{barber_id}/photo")
async def get_barber_photo(barber_id: int, request: Request):
    """Redirect to Telegram file URL for barber's photo."""
    async with get_repositories() as repos:
        emp = await repos["employee"].get_by_id(barber_id)
    if not emp or not emp.photo_file_id:
        raise HTTPException(404, "Фото не найдено")
    bot = getattr(request.app.state, "bot", None)
    if not bot:
        raise HTTPException(503, "Сервис недоступен")
    try:
        file = await bot.get_file(emp.photo_file_id)
        if not file.file_path:
            raise HTTPException(404, "Фото не найдено")
        url = f"https://api.telegram.org/file/bot{bot.token}/{file.file_path}"
        return RedirectResponse(url=url)
    except Exception:
        raise HTTPException(404, "Фото не найдено")


@router.get("")
async def list_barbers():
    async with get_repositories() as repos:
        employees = await repos["employee"].get_all()
    return [
        {
            "id": e.id,
            "name": e.name,
            "photo_file_id": e.photo_file_id,
        }
    for e in employees
    ]


@router.get("/{barber_id}/services")
async def get_barber_services(barber_id: int):
    async with get_repositories() as repos:
        emp = await repos["employee"].get_by_id(barber_id)
        if not emp:
            raise HTTPException(404, "Barber not found")
        services = await repos["employee"].get_services(barber_id)
    return [
        {
            "id": s.id,
            "name": s.name,
            "duration_minutes": s.duration_minutes,
            "price": s.price,
        }
    for s in services
    ]
