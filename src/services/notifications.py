import logging

from aiogram import Bot
from src.app_context import get_repositories

logger = logging.getLogger(__name__)


async def notify_booking_created(
    bot: Bot,
    booking_id: int,
    employee_id: int,
    employee_name: str,
    service_name: str,
    client_name: str,
    client_phone: str,
    client_telegram_id: int | None,
    datetime_str: str,
):
    """Notify employee (without phone), admin (with phone), and client (order confirmation)."""
    from src.config import Settings
    settings = Settings()

    async with get_repositories() as repos:
        emp = await repos["employee"].get_by_id(employee_id)
        if emp and emp.telegram_id:
            try:
                await bot.send_message(
                    emp.telegram_id,
                    f"Новая запись!\n\n"
                    f"Дата и время: {datetime_str}\n"
                    f"Услуга: {service_name}\n"
                    f"Клиент: {client_name}",
                )
            except Exception as e:
                logger.warning("Failed to notify employee %s: %s", emp.telegram_id, e)

    try:
        await bot.send_message(
            settings.admin_telegram_id,
            f"Новая запись #{booking_id}\n\n"
            f"Дата и время: {datetime_str}\n"
            f"Услуга: {service_name}\n"
            f"Клиент: {client_name}\n"
            f"Телефон: {client_phone}",
        )
    except Exception as e:
        logger.warning("Failed to notify admin: %s", e)

    if client_telegram_id:
        try:
            await bot.send_message(
                client_telegram_id,
                f"✅ Ваша запись подтверждена!\n\n"
                f"📅 {datetime_str}\n"
                f"👤 Мастер: {employee_name}\n"
                f"✂️ Услуга: {service_name}\n\n"
                f"Ждём вас!",
            )
        except Exception as e:
            logger.warning("Failed to notify client %s: %s", client_telegram_id, e)


async def send_reminder_2h(
    bot: Bot,
    client_telegram_id: int,
    employee_name: str,
    service_name: str,
    datetime_str: str,
) -> bool:
    """Send reminder 2 hours before appointment."""
    try:
        await bot.send_message(
            client_telegram_id,
            f"⏰ Напоминание: до приёма осталось 2 часа!\n\n"
            f"📅 {datetime_str}\n"
            f"👤 Мастер: {employee_name}\n"
            f"✂️ Услуга: {service_name}\n\n"
            f"Ждём вас!",
        )
        return True
    except Exception as e:
        logger.warning("Failed to send 2h reminder to %s: %s", client_telegram_id, e)
        return False


async def send_reminder_30m(
    bot: Bot,
    client_telegram_id: int,
    employee_name: str,
    service_name: str,
    datetime_str: str,
) -> bool:
    """Send reminder 30 minutes before appointment."""
    try:
        await bot.send_message(
            client_telegram_id,
            f"⏰ Через 30 минут ваш приём!\n\n"
            f"📅 {datetime_str}\n"
            f"👤 Мастер: {employee_name}\n"
            f"✂️ Услуга: {service_name}\n\n"
            f"Не опаздывайте!",
        )
        return True
    except Exception as e:
        logger.warning("Failed to send 30m reminder to %s: %s", client_telegram_id, e)
        return False


async def send_reminder_morning(
    bot: Bot,
    client_telegram_id: int,
    employee_name: str,
    service_name: str,
    datetime_str: str,
) -> bool:
    """Send morning reminder on the day of appointment."""
    try:
        await bot.send_message(
            client_telegram_id,
            f"☀️ Доброе утро! Сегодня ваш визит в барбершоп.\n\n"
            f"📅 {datetime_str}\n"
            f"👤 Мастер: {employee_name}\n"
            f"✂️ Услуга: {service_name}\n\n"
            f"Ждём вас!",
        )
        return True
    except Exception as e:
        logger.warning("Failed to send morning reminder to %s: %s", client_telegram_id, e)
        return False
