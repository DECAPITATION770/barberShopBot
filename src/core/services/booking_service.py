from datetime import datetime
from src.core.models.booking import Booking, BookingCreate
from src.core.repositories.booking_repo import IBookingRepository
from src.core.repositories.service_repo import IServiceRepository
from src.core.repositories.employee_repo import IEmployeeRepository


class BookingService:
    def __init__(
        self,
        booking_repo: IBookingRepository,
        service_repo: IServiceRepository,
        employee_repo: IEmployeeRepository,
    ):
        self._booking_repo = booking_repo
        self._service_repo = service_repo
        self._employee_repo = employee_repo

    async def create_booking(self, data: BookingCreate) -> dict | None:
        """Create booking. Returns error dict or None on success."""
        service = await self._service_repo.get_by_id(data.service_id)
        if not service:
            return {"error": "service_not_found"}

        employee_services = await self._employee_repo.get_services(data.employee_id)
        if not any(s.id == data.service_id for s in employee_services):
            return {"error": "service_not_available_for_employee"}

        if data.client_telegram_id is not None:
            active = await self._booking_repo.get_active_by_telegram_id(
                data.client_telegram_id
            )
            if active:
                return {"error": "active_booking_exists", "booking_id": active.id}

        booking = await self._booking_repo.create(data)
        return {"booking": booking}

    async def get_active_booking_by_telegram_id(
        self, telegram_id: int
    ) -> Booking | None:
        return await self._booking_repo.get_active_by_telegram_id(telegram_id)

    async def cancel_booking(
        self, booking_id: int, telegram_id: int | None = None, admin_override: bool = False
    ) -> bool:
        """Cancel booking if it belongs to telegram_id, or if admin_override. Returns True on success."""
        booking = await self._booking_repo.get_by_id(booking_id)
        if not booking:
            return False
        if not admin_override and booking.client_telegram_id != telegram_id:
            return False
        return await self._booking_repo.delete(booking_id)

    async def get_busy_slots(
        self, employee_id: int, date: datetime
    ) -> list[datetime]:
        bookings = await self._booking_repo.get_by_employee_and_date(
            employee_id, date
        )
        return [b.datetime for b in bookings]
