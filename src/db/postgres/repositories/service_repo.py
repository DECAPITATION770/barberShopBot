from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.models.service import Service, ServiceCreate
from src.core.repositories.service_repo import IServiceRepository
from src.db.postgres.models import ServiceModel


class PostgresServiceRepository(IServiceRepository):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_id(self, id: int) -> Service | None:
        result = await self._session.execute(
            select(ServiceModel).where(ServiceModel.id == id)
        )
        model = result.scalar_one_or_none()
        if not model:
            return None
        return self._to_domain(model)

    async def get_all(self) -> list[Service]:
        result = await self._session.execute(select(ServiceModel))
        models = result.scalars().all()
        return [self._to_domain(m) for m in models]

    async def create(self, data: ServiceCreate) -> Service:
        model = ServiceModel(
            name=data.name,
            duration_minutes=data.duration_minutes,
            price=data.price,
        )
        self._session.add(model)
        await self._session.flush()
        await self._session.refresh(model)
        return self._to_domain(model)

    async def update(self, id: int, **kwargs) -> Service | None:
        result = await self._session.execute(
            select(ServiceModel).where(ServiceModel.id == id)
        )
        model = result.scalar_one_or_none()
        if not model:
            return None
        for key, value in kwargs.items():
            if hasattr(model, key):
                setattr(model, key, value)
        await self._session.flush()
        await self._session.refresh(model)
        return self._to_domain(model)

    async def delete(self, id: int) -> bool:
        result = await self._session.execute(
            select(ServiceModel).where(ServiceModel.id == id)
        )
        model = result.scalar_one_or_none()
        if not model:
            return False
        await self._session.delete(model)
        await self._session.flush()
        return True

    def _to_domain(self, model: ServiceModel) -> Service:
        return Service(
            id=model.id,
            name=model.name,
            duration_minutes=model.duration_minutes,
            price=model.price,
        )
