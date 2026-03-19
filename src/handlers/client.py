from aiogram import Router, F
from aiogram.types import Message

from src.keyboards.client import get_main_menu_keyboard

router = Router(name="client")


@router.message(F.text == "/start")
async def cmd_start(message: Message, role: str, is_manager: bool = False):
    has_booking = False
    if role == "client" and message.from_user:
        from src.app_context import get_repositories, create_booking_service
        async with get_repositories() as repos:
            svc = create_booking_service(repos)
            booking = await svc.get_active_booking_by_telegram_id(message.from_user.id)
            has_booking = booking is not None

    if role == "admin":
        await message.answer(
            "Добро пожаловать, администратор! Используйте /admin для управления.",
            reply_markup=get_main_menu_keyboard(role, is_manager, has_booking),
        )
        return
    if role == "employee":
        await message.answer(
            "Добро пожаловать! Вы зарегистрированы как сотрудник. "
            "Вы будете получать уведомления о записях.",
            reply_markup=get_main_menu_keyboard(role, is_manager, has_booking),
        )
        return

    await message.answer(
        "Добро пожаловать в барбершоп! Нажмите кнопку ниже, чтобы записаться или посмотреть каталог."
        + (" У вас есть активная запись." if has_booking else ""),
        reply_markup=get_main_menu_keyboard(role, is_manager, has_booking),
    )
