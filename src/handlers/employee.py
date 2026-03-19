from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command

router = Router(name="employee")


@router.message(Command("start"), F.from_user)
async def employee_start(message: Message, role: str):
    if role == "employee":
        await message.answer(
            "Вы зарегистрированы как сотрудник. "
            "Вы будете получать уведомления о новых записях (без номера клиента)."
        )
