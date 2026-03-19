from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.models.settings import ShopSettings, ShopSettingsUpdate
from src.core.repositories.settings_repo import ISettingsRepository
from src.db.postgres.models import ShopSettingsModel


class PostgresSettingsRepository(ISettingsRepository):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get(self) -> ShopSettings | None:
        result = await self._session.execute(select(ShopSettingsModel).limit(1))
        model = result.scalar_one_or_none()
        if not model:
            return None
        return self._to_domain(model)

    async def get_or_create_default(self) -> ShopSettings:
        existing = await self.get()
        if existing:
            return existing
        model = ShopSettingsModel(
            work_start="09:00",
            work_end="21:00",
            slot_step_minutes=15,
        )
        self._session.add(model)
        await self._session.flush()
        await self._session.refresh(model)
        return self._to_domain(model)

    async def update(self, data: ShopSettingsUpdate) -> ShopSettings:
        settings = await self.get_or_create_default()
        result = await self._session.execute(
            select(ShopSettingsModel).where(ShopSettingsModel.id == settings.id)
        )
        model = result.scalar_one()
        if data.work_start is not None:
            model.work_start = data.work_start
        if data.work_end is not None:
            model.work_end = data.work_end
        if data.slot_step_minutes is not None:
            model.slot_step_minutes = data.slot_step_minutes
        await self._session.flush()
        await self._session.refresh(model)
        return self._to_domain(model)

    def _to_domain(self, model: ShopSettingsModel) -> ShopSettings:
        return ShopSettings(
            id=model.id,
            work_start=model.work_start,
            work_end=model.work_end,
            slot_step_minutes=model.slot_step_minutes,
        )
