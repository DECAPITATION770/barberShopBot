from sqlalchemy import select, delete, insert
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.models.employee import Employee, EmployeeCreate
from src.core.models.service import Service
from src.core.repositories.employee_repo import IEmployeeRepository
from src.db.postgres.models import EmployeeModel, ServiceModel, employee_services


class PostgresEmployeeRepository(IEmployeeRepository):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_id(self, id: int) -> Employee | None:
        result = await self._session.execute(
            select(EmployeeModel).where(EmployeeModel.id == id)
        )
        model = result.scalar_one_or_none()
        if not model:
            return None
        return await self._to_domain(model)

    async def get_by_telegram_id(self, telegram_id: int) -> Employee | None:
        result = await self._session.execute(
            select(EmployeeModel).where(EmployeeModel.telegram_id == telegram_id)
        )
        model = result.scalar_one_or_none()
        if not model:
            return None
        return await self._to_domain(model)

    async def get_all(self) -> list[Employee]:
        result = await self._session.execute(select(EmployeeModel))
        models = result.scalars().all()
        return [await self._to_domain(m) for m in models]

    async def create(self, data: EmployeeCreate) -> Employee:
        model = EmployeeModel(
            name=data.name,
            photo_file_id=data.photo_file_id,
            phone=data.phone,
            telegram_id=data.telegram_id,
            metadata_=data.metadata or {},
        )
        self._session.add(model)
        await self._session.flush()
        await self._session.refresh(model)
        return await self._to_domain(model)

    async def update(self, id: int, **kwargs) -> Employee | None:
        result = await self._session.execute(
            select(EmployeeModel).where(EmployeeModel.id == id)
        )
        model = result.scalar_one_or_none()
        if not model:
            return None
        for key, value in kwargs.items():
            if hasattr(model, key):
                setattr(model, key, value)
            elif key == "metadata":
                model.metadata_ = value
        await self._session.flush()
        await self._session.refresh(model)
        return await self._to_domain(model)

    async def delete(self, id: int) -> bool:
        result = await self._session.execute(
            select(EmployeeModel).where(EmployeeModel.id == id)
        )
        model = result.scalar_one_or_none()
        if not model:
            return False
        await self._session.delete(model)
        await self._session.flush()
        return True

    async def get_services(self, employee_id: int) -> list[Service]:
        result = await self._session.execute(
            select(ServiceModel)
            .join(employee_services)
            .where(employee_services.c.employee_id == employee_id)
        )
        models = result.scalars().all()
        return [
            Service(
                id=m.id,
                name=m.name,
                duration_minutes=m.duration_minutes,
                price=m.price,
            )
            for m in models
        ]

    async def set_services(self, employee_id: int, service_ids: list[int]) -> None:
        await self._session.execute(
            delete(employee_services).where(employee_services.c.employee_id == employee_id)
        )
        for sid in service_ids:
            await self._session.execute(
                insert(employee_services).values(
                    employee_id=employee_id, service_id=sid
                )
            )
        await self._session.flush()

    async def _to_domain(self, model: EmployeeModel) -> Employee:
        return Employee(
            id=model.id,
            name=model.name,
            photo_file_id=model.photo_file_id,
            phone=model.phone,
            telegram_id=model.telegram_id,
            metadata=model.metadata_,
        )
