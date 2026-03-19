from abc import abstractmethod
from src.core.models.manager import Manager, ManagerCreate


class IManagerRepository:
    @abstractmethod
    async def get_by_id(self, id: int) -> Manager | None:
        pass

    @abstractmethod
    async def get_by_telegram_id(self, telegram_id: int) -> Manager | None:
        pass

    @abstractmethod
    async def get_all(self) -> list[Manager]:
        pass

    @abstractmethod
    async def create(self, data: ManagerCreate) -> Manager:
        pass

    @abstractmethod
    async def delete(self, id: int) -> bool:
        pass

    @abstractmethod
    async def is_manager(self, telegram_id: int) -> bool:
        pass
