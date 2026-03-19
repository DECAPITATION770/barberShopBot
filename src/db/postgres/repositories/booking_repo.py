from datetime import datetime
from sqlalchemy import select, and_, update
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.models.booking import Booking, BookingCreate
from src.core.repositories.booking_repo import IBookingRepository
from src.db.postgres.models import BookingModel


class PostgresBookingRepository(IBookingRepository):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_id(self, id: int) -> Booking | None:
        result = await self._session.execute(
            select(BookingModel).where(BookingModel.id == id)
        )
        model = result.scalar_one_or_none()
        if not model:
            return None
        return self._to_domain(model)

    async def get_all(self) -> list[Booking]:
        result = await self._session.execute(select(BookingModel))
        models = result.scalars().all()
        return [self._to_domain(m) for m in models]

    async def get_by_employee_and_date(
        self, employee_id: int, dt: datetime
    ) -> list[Booking]:
        day_start = dt.replace(hour=0, minute=0, second=0, microsecond=0)
        day_end = day_start.replace(hour=23, minute=59, second=59, microsecond=999999)
        result = await self._session.execute(
            select(BookingModel).where(
                and_(
                    BookingModel.employee_id == employee_id,
                    BookingModel.datetime >= day_start,
                    BookingModel.datetime <= day_end,
                )
            )
        )
        models = result.scalars().all()
        return [self._to_domain(m) for m in models]

    async def get_active_by_telegram_id(self, telegram_id: int) -> Booking | None:
        now = datetime.now()
        result = await self._session.execute(
            select(BookingModel).where(
                and_(
                    BookingModel.client_telegram_id == telegram_id,
                    BookingModel.datetime >= now,
                )
            ).order_by(BookingModel.datetime.asc()).limit(1)
        )
        model = result.scalar_one_or_none()
        if not model:
            return None
        return self._to_domain(model)

    async def create(self, data: BookingCreate) -> Booking:
        model = BookingModel(
            employee_id=data.employee_id,
            service_id=data.service_id,
            client_name=data.client_name,
            client_phone=data.client_phone,
            client_telegram_id=data.client_telegram_id,
            datetime=data.datetime,
        )
        self._session.add(model)
        await self._session.flush()
        await self._session.refresh(model)
        return self._to_domain(model)

    async def delete(self, id: int) -> bool:
        result = await self._session.execute(
            select(BookingModel).where(BookingModel.id == id)
        )
        model = result.scalar_one_or_none()
        if not model:
            return False
        await self._session.delete(model)
        await self._session.flush()
        return True

    async def get_upcoming_for_reminders(
        self,
        reminder_type: str,
        dt_from: datetime,
        dt_to: datetime,
    ) -> list[Booking]:
        col = {
            "morning": BookingModel.reminder_morning_sent_at,
            "2h": BookingModel.reminder_2h_sent_at,
            "30m": BookingModel.reminder_30m_sent_at,
        }.get(reminder_type)
        if not col:
            return []
        result = await self._session.execute(
            select(BookingModel).where(
                and_(
                    BookingModel.datetime >= dt_from,
                    BookingModel.datetime <= dt_to,
                    BookingModel.client_telegram_id.isnot(None),
                    col.is_(None),
                )
            ).order_by(BookingModel.datetime.asc())
        )
        models = result.scalars().all()
        return [self._to_domain(m) for m in models]

    async def mark_reminder_sent(
        self,
        booking_id: int,
        reminder_type: str,
        sent_at: datetime,
    ) -> bool:
        col_name = {
            "morning": "reminder_morning_sent_at",
            "2h": "reminder_2h_sent_at",
            "30m": "reminder_30m_sent_at",
        }.get(reminder_type)
        if not col_name:
            return False
        await self._session.execute(
            update(BookingModel)
            .where(BookingModel.id == booking_id)
            .values({col_name: sent_at})
        )
        await self._session.flush()
        return True

    def _to_domain(self, model: BookingModel) -> Booking:
        return Booking(
            id=model.id,
            employee_id=model.employee_id,
            service_id=model.service_id,
            client_name=model.client_name,
            client_phone=model.client_phone,
            client_telegram_id=model.client_telegram_id,
            datetime=model.datetime,
        )
