from abc import abstractmethod
from src.core.models.settings import ShopSettings, ShopSettingsUpdate


class ISettingsRepository:
    @abstractmethod
    async def get(self) -> ShopSettings | None:
        pass

    @abstractmethod
    async def get_or_create_default(self) -> ShopSettings:
        pass

    @abstractmethod
    async def update(self, data: ShopSettingsUpdate) -> ShopSettings:
        pass
