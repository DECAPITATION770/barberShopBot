from abc import abstractmethod
from src.core.models.employee import Employee, EmployeeCreate
from src.core.models.service import Service


class IEmployeeRepository:
    @abstractmethod
    async def get_by_id(self, id: int) -> Employee | None:
        pass

    @abstractmethod
    async def get_by_telegram_id(self, telegram_id: int) -> Employee | None:
        pass

    @abstractmethod
    async def get_all(self) -> list[Employee]:
        pass

    @abstractmethod
    async def create(self, data: EmployeeCreate) -> Employee:
        pass

    @abstractmethod
    async def update(self, id: int, **kwargs) -> Employee | None:
        pass

    @abstractmethod
    async def delete(self, id: int) -> bool:
        pass

    @abstractmethod
    async def get_services(self, employee_id: int) -> list[Service]:
        pass

    @abstractmethod
    async def set_services(self, employee_id: int, service_ids: list[int]) -> None:
        pass
