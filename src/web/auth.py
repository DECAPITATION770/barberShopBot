"""Telegram WebApp initData validation and manager auth."""

import hashlib
import hmac
import logging
from urllib.parse import parse_qsl

from fastapi import Request, HTTPException, Depends

logger = logging.getLogger(__name__)


def _validate_init_data(init_data: str, bot_token: str) -> dict | None:
    """Validate Telegram WebApp initData. Returns parsed params if valid, else None."""
    if not init_data or not bot_token:
        return None
    try:
        parsed = dict(parse_qsl(init_data))
        hash_val = parsed.pop("hash", None)
        if not hash_val:
            return None
        data_check = "\n".join(f"{k}={v}" for k, v in sorted(parsed.items()))
        secret = hmac.new(
            b"WebAppData",
            bot_token.encode(),
            hashlib.sha256,
        ).digest()
        computed = hmac.new(secret, data_check.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(computed, hash_val):
            return None
        return parsed
    except Exception as e:
        logger.debug("initData validation failed: %s", e)
        return None


def _get_user_id_from_init_data(parsed: dict) -> int | None:
    """Extract user_id from validated initData."""
    import json
    user_str = parsed.get("user")
    if not user_str:
        return None
    try:
        user = json.loads(user_str)
        return user.get("id")
    except (json.JSONDecodeError, TypeError):
        return None


async def require_manager(request: Request) -> int:
    """
    Dependency: require X-Telegram-Init-Data header, validate it,
    check user is manager. Returns telegram_id.
    """
    init_data = request.headers.get("X-Telegram-Init-Data")
    if not init_data:
        raise HTTPException(401, "Требуется X-Telegram-Init-Data")
    bot = getattr(request.app.state, "bot", None)
    if not bot:
        raise HTTPException(503, "Сервис недоступен")
    parsed = _validate_init_data(init_data, bot.token)
    if not parsed:
        raise HTTPException(401, "Неверные данные авторизации")
    user_id = _get_user_id_from_init_data(parsed)
    if not user_id:
        raise HTTPException(401, "Пользователь не найден")
    from src.app_context import get_repositories
    async with get_repositories() as repos:
        is_mgr = await repos["manager"].is_manager(user_id)
    if not is_mgr:
        raise HTTPException(403, "Доступ запрещён")
    return user_id


async def require_admin(request: Request) -> int:
    """Dependency: require admin via initData. Returns telegram_id."""
    init_data = request.headers.get("X-Telegram-Init-Data")
    if not init_data:
        raise HTTPException(401, "Требуется X-Telegram-Init-Data")
    bot = getattr(request.app.state, "bot", None)
    if not bot:
        raise HTTPException(503, "Сервис недоступен")
    parsed = _validate_init_data(init_data, bot.token)
    if not parsed:
        raise HTTPException(401, "Неверные данные авторизации")
    user_id = _get_user_id_from_init_data(parsed)
    if not user_id:
        raise HTTPException(401, "Пользователь не найден")
    from src.config import Settings
    settings = Settings()
    if user_id != settings.admin_telegram_id:
        raise HTTPException(403, "Доступ запрещён")
    return user_id
