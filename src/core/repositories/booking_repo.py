from abc import abstractmethod
from datetime import datetime
from src.core.models.booking import Booking, BookingCreate


class IBookingRepository:
    @abstractmethod
    async def get_by_id(self, id: int) -> Booking | None:
        pass

    @abstractmethod
    async def get_all(self) -> list[Booking]:
        pass

    @abstractmethod
    async def get_by_employee_and_date(
        self, employee_id: int, date: datetime
    ) -> list[Booking]:
        pass

    @abstractmethod
    async def create(self, data: BookingCreate) -> Booking:
        pass

    @abstractmethod
    async def get_active_by_telegram_id(self, telegram_id: int) -> Booking | None:
        """Return active booking (datetime >= now) for given telegram_id, or None."""
        pass

    @abstractmethod
    async def delete(self, id: int) -> bool:
        pass

    @abstractmethod
    async def get_upcoming_for_reminders(
        self,
        reminder_type: str,
        dt_from: datetime,
        dt_to: datetime,
    ) -> list[Booking]:
        """Return bookings with client_telegram_id in [dt_from, dt_to] where the given reminder hasn't been sent."""
        pass

    @abstractmethod
    async def mark_reminder_sent(
        self,
        booking_id: int,
        reminder_type: str,
        sent_at: datetime,
    ) -> bool:
        """Mark reminder as sent. reminder_type: 'morning' | '2h' | '30m'."""
        pass
