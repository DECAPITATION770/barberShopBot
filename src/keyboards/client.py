from aiogram.types import WebAppInfo, InlineKeyboardMarkup, InlineKeyboardButton
from src.config import Settings

settings = Settings()


def get_main_menu_keyboard(
    role: str = "client",
    is_manager: bool = False,
    has_active_booking: bool = False,
) -> InlineKeyboardMarkup:
    base_url = settings.webapp_url.rstrip("/")
    first_btn = (
        InlineKeyboardButton(
            text="📅 Моя запись",
            web_app=WebAppInfo(url=f"{base_url}/?mode=existing-booking"),
        )
        if has_active_booking
        else InlineKeyboardButton(
            text="Записаться",
            web_app=WebAppInfo(url=f"{base_url}/"),
        )
    )
    rows = [
        [
            first_btn,
            InlineKeyboardButton(
                text="Каталог",
                web_app=WebAppInfo(url=f"{base_url}/?mode=catalog"),
            ),
        ],
    ]
    if role == "manager" or role == "admin" or is_manager:
        rows.append(
            [
                InlineKeyboardButton(
                    text="Управление товарами",
                    web_app=WebAppInfo(url=f"{base_url}/?mode=manager"),
                )
            ]
        )
    return InlineKeyboardMarkup(inline_keyboard=rows)
