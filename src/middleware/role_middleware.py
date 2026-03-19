from typing import Callable, Dict, Any, Awaitable
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject

from src.config import Settings
from src.app_context import get_repositories

settings = Settings()


class RoleMiddleware(BaseMiddleware):
    """Determines user role: admin, employee, or client."""

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        user = getattr(event, "from_user", None)
        if not user:
            return await handler(event, data)

        role = "client"
        is_manager = False
        if user.id == settings.admin_telegram_id:
            role = "admin"
        else:
            async with get_repositories() as repos:
                is_manager = await repos["manager"].is_manager(user.id)
                emp = await repos["employee"].get_by_telegram_id(user.id)
                if is_manager:
                    role = "manager"
                elif emp:
                    role = "employee"

        data["role"] = role
        data["is_manager"] = is_manager
        data["user_id"] = user.id
        return await handler(event, data)
