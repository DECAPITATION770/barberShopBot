from abc import abstractmethod
from src.core.models.service import Service, ServiceCreate


class IServiceRepository:
    @abstractmethod
    async def get_by_id(self, id: int) -> Service | None:
        pass

    @abstractmethod
    async def get_all(self) -> list[Service]:
        pass

    @abstractmethod
    async def create(self, data: ServiceCreate) -> Service:
        pass

    @abstractmethod
    async def update(self, id: int, **kwargs) -> Service | None:
        pass

    @abstractmethod
    async def delete(self, id: int) -> bool:
        pass
