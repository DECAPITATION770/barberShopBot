"""Scheduler jobs for booking reminders."""
import logging
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from aiogram import Bot

from src.app_context import get_repositories
from src.config import Settings
from src.services.notifications import (
    send_reminder_2h,
    send_reminder_30m,
    send_reminder_morning,
)

logger = logging.getLogger(__name__)


async def run_reminder_job(bot: Bot, reminder_type: str) -> int:
    """
    Run reminder job for given type.
    Returns number of reminders sent.
    reminder_type: 'morning' | '2h' | '30m'
    """
    settings = Settings()
    tz = ZoneInfo(settings.reminder_timezone)
    now = datetime.now(tz)
    sent = 0

    utc = ZoneInfo("UTC")

    def _naive_utc(dt: datetime) -> datetime:
        """Convert to UTC and strip tzinfo for DB comparison (DB stores UTC as naive)."""
        if dt.tzinfo:
            dt = dt.astimezone(utc)
        return dt.replace(tzinfo=None) if dt.tzinfo else dt

    if reminder_type == "morning":
        day_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        day_end = day_start.replace(hour=23, minute=59, second=59, microsecond=999999)
        dt_from = _naive_utc(day_start)
        dt_to = _naive_utc(day_end)
    elif reminder_type == "2h":
        target = now + timedelta(hours=2)
        dt_from = _naive_utc(target - timedelta(minutes=5))
        dt_to = _naive_utc(target + timedelta(minutes=5))
    elif reminder_type == "30m":
        target = now + timedelta(minutes=30)
        dt_from = _naive_utc(target - timedelta(minutes=5))
        dt_to = _naive_utc(target + timedelta(minutes=5))
    else:
        return 0

    async with get_repositories() as repos:
        booking_repo = repos["booking"]
        employee_repo = repos["employee"]
        service_repo = repos["service"]

        bookings = await booking_repo.get_upcoming_for_reminders(
            reminder_type, dt_from, dt_to
        )

        for booking in bookings:
            if not booking.client_telegram_id:
                continue
            emp = await employee_repo.get_by_id(booking.employee_id)
            svc = await service_repo.get_by_id(booking.service_id)
            emp_name = emp.name if emp else "?"
            svc_name = svc.name if svc else "?"
            # booking.datetime is UTC (naive); convert to local for display
            dt_local = datetime(
                booking.datetime.year,
                booking.datetime.month,
                booking.datetime.day,
                booking.datetime.hour,
                booking.datetime.minute,
                tzinfo=utc,
            ).astimezone(tz)
            dt_str = dt_local.strftime("%d.%m.%Y %H:%M")

            if reminder_type == "morning":
                ok = await send_reminder_morning(
                    bot, booking.client_telegram_id, emp_name, svc_name, dt_str
                )
            elif reminder_type == "2h":
                ok = await send_reminder_2h(
                    bot, booking.client_telegram_id, emp_name, svc_name, dt_str
                )
            elif reminder_type == "30m":
                ok = await send_reminder_30m(
                    bot, booking.client_telegram_id, emp_name, svc_name, dt_str
                )
            else:
                continue

            if ok:
                await booking_repo.mark_reminder_sent(
                    booking.id, reminder_type, _naive_utc(datetime.now(tz))
                )
                sent += 1
                logger.info("Sent %s reminder for booking #%s", reminder_type, booking.id)

    return sent
