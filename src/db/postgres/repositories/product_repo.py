from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.core.models.product import (
    Product,
    ProductWithPhotos,
    ProductCreate,
    ProductUpdate,
    ProductPhoto,
    ProductPhotoCreate,
)
from src.core.repositories.product_repo import IProductRepository
from src.db.postgres.models import ProductModel, ProductPhotoModel


class PostgresProductRepository(IProductRepository):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_id(self, id: int) -> Product | None:
        result = await self._session.execute(
            select(ProductModel).where(ProductModel.id == id)
        )
        model = result.scalar_one_or_none()
        if not model:
            return None
        return self._to_domain(model)

    async def get_by_id_with_photos(self, id: int) -> ProductWithPhotos | None:
        result = await self._session.execute(
            select(ProductModel)
            .options(selectinload(ProductModel.photos))
            .where(ProductModel.id == id)
        )
        model = result.scalar_one_or_none()
        if not model:
            return None
        return self._to_domain_with_photos(model)

    async def get_all(self, active_only: bool = False) -> list[Product]:
        q = select(ProductModel)
        if active_only:
            q = q.where(ProductModel.is_active == True)
        q = q.order_by(ProductModel.id)
        result = await self._session.execute(q)
        models = result.scalars().all()
        return [self._to_domain(m) for m in models]

    async def get_all_with_photos(self, active_only: bool = False) -> list[ProductWithPhotos]:
        q = (
            select(ProductModel)
            .options(selectinload(ProductModel.photos))
            .order_by(ProductModel.id)
        )
        if active_only:
            q = q.where(ProductModel.is_active == True)
        result = await self._session.execute(q)
        models = result.scalars().all()
        return [self._to_domain_with_photos(m) for m in models]

    async def create(self, data: ProductCreate) -> Product:
        model = ProductModel(
            name=data.name,
            description=data.description,
            price=data.price,
            characteristics=data.characteristics or {},
            is_active=data.is_active,
        )
        self._session.add(model)
        await self._session.flush()
        await self._session.refresh(model)
        return self._to_domain(model)

    async def update(self, id: int, data: ProductUpdate) -> Product | None:
        result = await self._session.execute(
            select(ProductModel).where(ProductModel.id == id)
        )
        model = result.scalar_one_or_none()
        if not model:
            return None
        for key, value in data.model_dump(exclude_unset=True).items():
            setattr(model, key, value)
        await self._session.flush()
        await self._session.refresh(model)
        return self._to_domain(model)

    async def delete(self, id: int) -> bool:
        result = await self._session.execute(
            select(ProductModel).where(ProductModel.id == id)
        )
        model = result.scalar_one_or_none()
        if not model:
            return False
        await self._session.delete(model)
        await self._session.flush()
        return True

    async def add_photo(self, data: ProductPhotoCreate) -> ProductPhoto:
        model = ProductPhotoModel(
            product_id=data.product_id,
            file_id=data.file_id,
            sort_order=data.sort_order,
        )
        self._session.add(model)
        await self._session.flush()
        await self._session.refresh(model)
        return ProductPhoto(
            id=model.id,
            product_id=model.product_id,
            file_id=model.file_id,
            sort_order=model.sort_order,
        )

    async def delete_photo(self, photo_id: int) -> bool:
        result = await self._session.execute(
            select(ProductPhotoModel).where(ProductPhotoModel.id == photo_id)
        )
        model = result.scalar_one_or_none()
        if not model:
            return False
        await self._session.delete(model)
        await self._session.flush()
        return True

    async def reorder_photos(self, product_id: int, photo_ids: list[int]) -> None:
        result = await self._session.execute(
            select(ProductPhotoModel)
            .where(ProductPhotoModel.product_id == product_id)
            .where(ProductPhotoModel.id.in_(photo_ids))
        )
        models = {m.id: m for m in result.scalars().all()}
        for order, pid in enumerate(photo_ids):
            if pid in models:
                models[pid].sort_order = order
        await self._session.flush()

    def _to_domain(self, model: ProductModel) -> Product:
        return Product(
            id=model.id,
            name=model.name,
            description=model.description,
            price=model.price,
            characteristics=model.characteristics or {},
            is_active=model.is_active,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )

    def _to_domain_with_photos(self, model: ProductModel) -> ProductWithPhotos:
        photos = [
            ProductPhoto(
                id=p.id,
                product_id=p.product_id,
                file_id=p.file_id,
                sort_order=p.sort_order,
            )
            for p in sorted(model.photos, key=lambda x: x.sort_order)
        ]
        return ProductWithPhotos(
            id=model.id,
            name=model.name,
            description=model.description,
            price=model.price,
            characteristics=model.characteristics or {},
            is_active=model.is_active,
            created_at=model.created_at,
            updated_at=model.updated_at,
            photos=photos,
        )
