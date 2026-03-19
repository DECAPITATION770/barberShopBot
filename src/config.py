"""Configuration. Datetimes in DB are stored as naive UTC (from frontend toISOString)."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    bot_token: str
    bot_username: str | None = None
    admin_telegram_id: int
    database_url: str = "postgresql+asyncpg://user:password@localhost:5432/barbershop"
    webapp_url: str = "http://localhost:5173"
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    reminder_timezone: str = "Asia/Tashkent"
    reminder_morning_hour: int = 8
