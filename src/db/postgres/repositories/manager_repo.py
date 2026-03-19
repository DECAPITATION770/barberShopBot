from sqlalchemy import select, delete

from src.core.models.manager import Manager, ManagerCreate
from src.core.repositories.manager_repo import IManagerRepository
from src.db.postgres.models import ManagerModel
from sqlalchemy.ext.asyncio import AsyncSession


class PostgresManagerRepository(IManagerRepository):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_id(self, id: int) -> Manager | None:
        result = await self._session.execute(
            select(ManagerModel).where(ManagerModel.id == id)
        )
        model = result.scalar_one_or_none()
        if not model:
            return None
        return Manager(id=model.id, telegram_id=model.telegram_id)

    async def get_by_telegram_id(self, telegram_id: int) -> Manager | None:
        result = await self._session.execute(
            select(ManagerModel).where(ManagerModel.telegram_id == telegram_id)
        )
        model = result.scalar_one_or_none()
        if not model:
            return None
        return Manager(id=model.id, telegram_id=model.telegram_id)

    async def get_all(self) -> list[Manager]:
        result = await self._session.execute(select(ManagerModel))
        models = result.scalars().all()
        return [Manager(id=m.id, telegram_id=m.telegram_id) for m in models]

    async def create(self, data: ManagerCreate) -> Manager:
        model = ManagerModel(telegram_id=data.telegram_id)
        self._session.add(model)
        await self._session.flush()
        await self._session.refresh(model)
        return Manager(id=model.id, telegram_id=model.telegram_id)

    async def delete(self, id: int) -> bool:
        result = await self._session.execute(
            select(ManagerModel).where(ManagerModel.id == id)
        )
        model = result.scalar_one_or_none()
        if not model:
            return False
        await self._session.delete(model)
        await self._session.flush()
        return True

    async def is_manager(self, telegram_id: int) -> bool:
        m = await self.get_by_telegram_id(telegram_id)
        return m is not None
