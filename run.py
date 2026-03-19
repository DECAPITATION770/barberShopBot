"""
Run bot and API together.
"""
import asyncio
import logging
import subprocess
import sys

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from aiogram import Bot
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram import Dispatcher
import uvicorn

from src.config import Settings
from src.db.postgres.database import init_db
from src.handlers import router
from src.middleware.role_middleware import RoleMiddleware
from src.services.reminder_scheduler import run_reminder_job
from src.web.main import app

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

settings = Settings()


def setup_reminder_scheduler(bot: Bot) -> AsyncIOScheduler:
    """Create and configure reminder scheduler."""
    scheduler = AsyncIOScheduler(timezone=settings.reminder_timezone)

    async def job_2h_30m():
        try:
            await run_reminder_job(bot, "2h")
            await run_reminder_job(bot, "30m")
        except Exception as e:
            logger.exception("Reminder job (2h/30m) failed: %s", e)

    async def job_morning():
        try:
            await run_reminder_job(bot, "morning")
        except Exception as e:
            logger.exception("Reminder job (morning) failed: %s", e)

    scheduler.add_job(
        job_2h_30m,
        "interval",
        minutes=1,
        id="reminder_2h_30m",
    )
    scheduler.add_job(
        job_morning,
        "cron",
        hour=settings.reminder_morning_hour,
        minute=0,
        id="reminder_morning",
    )
    return scheduler


async def start_bot(bot: Bot):
    dp = Dispatcher()
    dp.message.middleware(RoleMiddleware())
    dp.callback_query.middleware(RoleMiddleware())
    dp.include_router(router)
    scheduler = setup_reminder_scheduler(bot)
    scheduler.start()
    logger.info("Reminder scheduler started")
    try:
        await dp.start_polling(bot)
    finally:
        scheduler.shutdown(wait=False)


def main():
    # Run Alembic migrations before starting
    result = subprocess.run(
        [sys.executable, "-m", "alembic", "upgrade", "head"],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        # DB may have been created with create_all; tables exist but alembic_version is behind
        if "already exists" in (result.stderr or ""):
            logger.warning("Tables already exist, stamping to 002 and retrying...")
            subprocess.run(
                [sys.executable, "-m", "alembic", "stamp", "002"],
                capture_output=True,
                check=True,
            )
            result = subprocess.run(
                [sys.executable, "-m", "alembic", "upgrade", "head"],
                capture_output=True,
                text=True,
            )
        if result.returncode != 0:
            logger.error("Migration failed: %s", result.stderr)
            raise RuntimeError("Alembic migration failed")
    logger.info("Migrations applied")

    async def run():
        await init_db()
        bot = Bot(
            token=settings.bot_token,
            default=DefaultBotProperties(parse_mode=ParseMode.HTML),
        )
        app.state.bot = bot
        config = uvicorn.Config(
            app,
            host=settings.api_host,
            port=settings.api_port,
            log_level="info",
        )
        server = uvicorn.Server(config)
        await asyncio.gather(
            server.serve(),
            start_bot(bot),
        )

    asyncio.run(run())


if __name__ == "__main__":
    main()
