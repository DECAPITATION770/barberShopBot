"""Application context - repositories and services with DB session."""

from contextlib import asynccontextmanager
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.postgres.database import async_session
from src.db.postgres.repositories import (
    PostgresEmployeeRepository,
    PostgresServiceRepository,
    PostgresBookingRepository,
    PostgresSettingsRepository,
    PostgresProductRepository,
    PostgresManagerRepository,
)
from src.core.services.booking_service import BookingService


@asynccontextmanager
async def get_repositories():
    """Yield repositories with a single session. Commits on exit."""
    async with async_session() as session:
        try:
            yield {
                "employee": PostgresEmployeeRepository(session),
                "service": PostgresServiceRepository(session),
                "booking": PostgresBookingRepository(session),
                "settings": PostgresSettingsRepository(session),
                "product": PostgresProductRepository(session),
                "manager": PostgresManagerRepository(session),
            }
            await session.commit()
        except Exception:
            await session.rollback()
            raise


def create_booking_service(repos: dict) -> BookingService:
    return BookingService(
        booking_repo=repos["booking"],
        service_repo=repos["service"],
        employee_repo=repos["employee"],
    )
