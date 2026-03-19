from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.exceptions import TelegramBadRequest
from sqlalchemy.exc import IntegrityError

from src.core.models.employee import EmployeeCreate
from src.core.models.service import ServiceCreate
from src.core.models.settings import ShopSettingsUpdate
from src.core.models.manager import ManagerCreate
from src.keyboards.admin import (
    get_admin_menu_keyboard,
    get_employees_keyboard,
    get_managers_keyboard,
    get_confirm_delete_manager_keyboard,
    get_services_keyboard,
    get_settings_keyboard,
    get_cancel_keyboard,
    get_skip_keyboard,
    get_confirm_delete_employee_keyboard,
    get_confirm_delete_service_keyboard,
    get_work_hours_keyboard,
    get_edit_employee_keyboard,
    get_edit_service_keyboard,
    get_services_select_keyboard,
    get_bookings_keyboard,
)

router = Router(name="admin")


class AddEmployeeStates(StatesGroup):
    name = State()
    photo = State()
    phone = State()
    telegram_id = State()
    services = State()


class AddServiceStates(StatesGroup):
    name = State()
    duration = State()
    price = State()


class SettingsStates(StatesGroup):
    work_start = State()
    work_end = State()
    slot_step = State()


class EditEmployeeStates(StatesGroup):
    name = State()
    phone = State()
    photo = State()
    services = State()


class EditServiceStates(StatesGroup):
    name = State()
    duration = State()
    price = State()


class AddManagerStates(StatesGroup):
    telegram_id = State()


def is_admin(role: str) -> bool:
    return role == "admin"


async def _edit_message_or_caption(msg, text: str, reply_markup=None):
    """Edit message text or caption. Works for both photo (caption) and text messages."""
    if msg.photo:
        await msg.edit_caption(caption=text, reply_markup=reply_markup)
    else:
        await msg.edit_text(text, reply_markup=reply_markup)


@router.message(Command("admin"), F.from_user)
async def cmd_admin(message: Message, role: str):
    if not is_admin(role):
        return
    await message.answer(
        "🔧 Панель администратора",
        reply_markup=get_admin_menu_keyboard(),
    )


@router.callback_query(F.data == "admin:menu")
async def admin_menu(callback: CallbackQuery, role: str):
    if not is_admin(role):
        await callback.answer("Нет доступа")
        return
    await callback.message.edit_text(
        "🔧 Панель администратора",
        reply_markup=get_admin_menu_keyboard(),
    )
    await callback.answer()


@router.callback_query(F.data == "admin:employees")
async def admin_employees(callback: CallbackQuery, role: str):
    if not is_admin(role):
        await callback.answer("Нет доступа")
        return
    from src.app_context import get_repositories

    async with get_repositories() as repos:
        employees = await repos["employee"].get_all()
    await callback.message.edit_text(
        "👥 Сотрудники\n───────────────\nВыберите действие:",
        reply_markup=get_employees_keyboard(employees),
    )
    await callback.answer()


@router.callback_query(F.data == "admin:services")
async def admin_services(callback: CallbackQuery, role: str):
    if not is_admin(role):
        await callback.answer("Нет доступа")
        return
    from src.app_context import get_repositories

    async with get_repositories() as repos:
        services = await repos["service"].get_all()
    await callback.message.edit_text(
        "✂️ Услуги\n───────────────\nВыберите действие:",
        reply_markup=get_services_keyboard(services),
    )
    await callback.answer()


@router.callback_query(F.data == "admin:managers")
async def admin_managers(callback: CallbackQuery, role: str):
    if not is_admin(role):
        await callback.answer("Нет доступа")
        return
    from src.app_context import get_repositories
    async with get_repositories() as repos:
        managers = await repos["manager"].get_all()
    await callback.message.edit_text(
        "🛒 Менеджеры маркета\n───────────────\n"
        "Менеджеры могут добавлять товары в каталог через WebApp «Управление товарами».\n"
        "Выберите действие:",
        reply_markup=get_managers_keyboard(managers),
    )
    await callback.answer()


@router.callback_query(F.data == "admin:mgr_add")
async def admin_mgr_add_start(callback: CallbackQuery, role: str, state: FSMContext):
    if not is_admin(role):
        await callback.answer("Нет доступа")
        return
    await state.set_state(AddManagerStates.telegram_id)
    await callback.message.edit_text(
        "Введите Telegram ID менеджера (число, например 123456789):",
        reply_markup=get_cancel_keyboard(),
    )
    await callback.answer()


@router.message(AddManagerStates.telegram_id, F.text)
async def admin_mgr_add_tgid(message: Message, state: FSMContext, role: str):
    if not is_admin(role):
        return
    try:
        tg_id = int(message.text.strip())
        if not 5 <= len(str(tg_id)) <= 15:
            raise ValueError("Invalid length")
    except ValueError:
        await message.answer("Введите числовой Telegram ID (5–15 цифр):")
        return
    await state.clear()
    try:
        from src.app_context import get_repositories
        async with get_repositories() as repos:
            mgr = await repos["manager"].create(ManagerCreate(telegram_id=tg_id))
        await message.answer(f"✅ Менеджер (ID {mgr.telegram_id}) добавлен!")
        async with get_repositories() as repos:
            managers = await repos["manager"].get_all()
        await message.answer("🛒 Менеджеры маркета", reply_markup=get_managers_keyboard(managers))
    except IntegrityError:
        from src.app_context import get_repositories
        async with get_repositories() as repos:
            managers = await repos["manager"].get_all()
        await message.answer(
            "❌ Менеджер с таким Telegram ID уже есть.",
            reply_markup=get_managers_keyboard(managers),
        )


@router.callback_query(F.data.startswith("admin:mgr_info:"))
async def admin_mgr_info(callback: CallbackQuery, role: str):
    if not is_admin(role):
        await callback.answer("Нет доступа")
        return
    mgr_id = int(callback.data.split(":")[-1])
    from src.app_context import get_repositories
    async with get_repositories() as repos:
        mgr = await repos["manager"].get_by_id(mgr_id)
    if mgr:
        await callback.answer(f"Telegram ID: {mgr.telegram_id}")
    else:
        await callback.answer("Не найден")


@router.callback_query(F.data.startswith("admin:mgr_del:"))
async def admin_mgr_del(callback: CallbackQuery, role: str):
    if not is_admin(role):
        await callback.answer("Нет доступа")
        return
    mgr_id = int(callback.data.split(":")[-1])
    from src.app_context import get_repositories
    async with get_repositories() as repos:
        mgr = await repos["manager"].get_by_id(mgr_id)
    if not mgr:
        await callback.answer("Менеджер не найден")
        return
    await callback.message.edit_text(
        f"Удалить менеджера с Telegram ID {mgr.telegram_id}?",
        reply_markup=get_confirm_delete_manager_keyboard(mgr_id, mgr.telegram_id),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("admin:mgr_del_confirm:"))
async def admin_mgr_del_confirm(callback: CallbackQuery, role: str):
    if not is_admin(role):
        await callback.answer("Нет доступа")
        return
    mgr_id = int(callback.data.split(":")[-1])
    from src.app_context import get_repositories
    async with get_repositories() as repos:
        ok = await repos["manager"].delete(mgr_id)
    if ok:
        await callback.message.edit_text("✅ Менеджер удалён")
    async with get_repositories() as repos:
        managers = await repos["manager"].get_all()
    await callback.message.edit_text(
        "🛒 Менеджеры маркета",
        reply_markup=get_managers_keyboard(managers),
    )
    await callback.answer()


@router.callback_query(F.data == "admin:settings")
async def admin_settings(callback: CallbackQuery, role: str):
    if not is_admin(role):
        await callback.answer("Нет доступа")
        return
    from src.app_context import get_repositories

    async with get_repositories() as repos:
        settings_obj = await repos["settings"].get_or_create_default()
    await callback.message.edit_text(
        "⚙️ Настройки\n───────────────\n"
        f"Начало: {settings_obj.work_start}\n"
        f"Конец: {settings_obj.work_end}\n"
        f"Шаг (мин): {settings_obj.slot_step_minutes}",
        reply_markup=get_settings_keyboard(),
    )
    await callback.answer()


@router.callback_query(F.data == "admin:stats")
async def admin_stats(callback: CallbackQuery, role: str):
    if not is_admin(role):
        await callback.answer("Нет доступа")
        return
    from datetime import datetime, timedelta
    from src.app_context import get_repositories

    async with get_repositories() as repos:
        bookings = await repos["booking"].get_all()
        products = await repos["product"].get_all()
        managers = await repos["manager"].get_all()
        employees = await repos["employee"].get_all()
        services = await repos["service"].get_all()

    now = datetime.now().replace(tzinfo=None)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week_start = today_start - timedelta(days=today_start.weekday())
    tomorrow = today_start + timedelta(days=1)

    def _dt(b):
        d = b.datetime
        return d.replace(tzinfo=None) if d.tzinfo else d

    today_count = sum(1 for b in bookings if today_start <= _dt(b) < tomorrow)
    week_count = sum(1 for b in bookings if _dt(b) >= week_start)
    active_products = sum(1 for p in products if p.is_active)

    text = (
        "📊 Статистика\n───────────────\n"
        f"📅 Записей сегодня: {today_count}\n"
        f"📅 Записей за неделю: {week_count}\n"
        f"🛒 Товаров в каталоге: {active_products} / {len(products)}\n"
        f"👤 Менеджеров: {len(managers)}\n"
        f"👥 Сотрудников: {len(employees)}\n"
        f"✂️ Услуг: {len(services)}"
    )
    await callback.message.edit_text(
        text,
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[[InlineKeyboardButton(text="◀️ Назад", callback_data="admin:menu")]]
        ),
    )
    await callback.answer()


@router.callback_query(F.data == "admin:bookings")
async def admin_bookings(callback: CallbackQuery, role: str):
    if not is_admin(role):
        await callback.answer("Нет доступа")
        return
    from datetime import datetime, timedelta
    from src.app_context import get_repositories

    async with get_repositories() as repos:
        bookings = await repos["booking"].get_all()
        employees = {e.id: e for e in await repos["employee"].get_all()}
        services = {s.id: s for s in await repos["service"].get_all()}

    now = datetime.now().replace(tzinfo=None)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week_start = today_start - timedelta(days=today_start.weekday())
    tomorrow = today_start + timedelta(days=1)

    def _dt(b):
        d = b.datetime
        return d.replace(tzinfo=None) if d.tzinfo else d

    today_count = sum(1 for b in bookings if today_start <= _dt(b) < tomorrow)
    week_count = sum(1 for b in bookings if _dt(b) >= week_start)

    if not bookings:
        text = (
            "📅 Записи\n───────────────\n"
            f"📊 Сегодня: {today_count} | За неделю: {week_count}\n\n"
            "Записей пока нет."
        )
    else:
        lines = [
            "📅 Записи\n───────────────\n",
            f"📊 Сегодня: {today_count} | За неделю: {week_count}\n",
        ]
        for b in sorted(bookings, key=lambda x: x.datetime):
            emp = employees.get(b.employee_id, "?")
            emp_name = emp.name if hasattr(emp, "name") else str(emp)
            svc = services.get(b.service_id, "?")
            svc_name = svc.name if hasattr(svc, "name") else str(svc)
            lines.append(
                f"{b.datetime.strftime('%d.%m %H:%M')} · {emp_name} · {svc_name}\n"
                f"   Клиент: {b.client_name}, тел: {b.client_phone}"
            )
        text = "\n\n".join(lines)

    try:
        await callback.message.edit_text(text, reply_markup=get_bookings_keyboard())
    except TelegramBadRequest as e:
        if "message is not modified" not in str(e).lower():
            raise
    await callback.answer()


# --- Add Employee ---
@router.callback_query(F.data == "admin:emp_add")
async def admin_emp_add_start(callback: CallbackQuery, role: str, state: FSMContext):
    if not is_admin(role):
        await callback.answer("Нет доступа")
        return
    await state.set_state(AddEmployeeStates.name)
    await callback.message.edit_text(
        "Добавление сотрудника. Введите имя:",
        reply_markup=get_cancel_keyboard(),
    )
    await callback.answer()


@router.message(AddEmployeeStates.name, F.text)
async def admin_emp_add_name(message: Message, state: FSMContext, role: str):
    if not is_admin(role):
        return
    name = message.text.strip()
    if len(name) < 2 or len(name) > 100:
        await message.answer("Имя должно быть от 2 до 100 символов.")
        return
    await state.update_data(name=name)
    await state.set_state(AddEmployeeStates.photo)
    await message.answer("Отправьте фото сотрудника:", reply_markup=get_skip_keyboard())


@router.message(AddEmployeeStates.photo, F.photo)
async def admin_emp_add_photo(message: Message, state: FSMContext, role: str):
    if not is_admin(role):
        return
    await state.update_data(photo_file_id=message.photo[-1].file_id)
    await state.set_state(AddEmployeeStates.phone)
    await message.answer("Введите телефон:", reply_markup=get_skip_keyboard())


@router.callback_query(F.data == "admin:skip")
async def admin_skip_cb(callback: CallbackQuery, state: FSMContext, role: str):
    if not is_admin(role):
        await callback.answer("Нет доступа")
        return
    current = await state.get_state()
    if current == AddEmployeeStates.photo.state:
        await state.set_state(AddEmployeeStates.phone)
        await callback.message.edit_text("Введите телефон:", reply_markup=get_skip_keyboard())
    elif current == AddEmployeeStates.phone.state:
        await state.update_data(phone=None)
        await state.set_state(AddEmployeeStates.telegram_id)
        await callback.message.edit_text("Введите Telegram ID сотрудника:", reply_markup=get_skip_keyboard())
    elif current == AddEmployeeStates.telegram_id.state:
        await state.update_data(telegram_id=None)
        await state.set_state(AddEmployeeStates.services)
        from src.app_context import get_repositories
        async with get_repositories() as repos:
            services = await repos["service"].get_all()
        svc_list = "\n".join(f"{s.id}. {s.name} ({s.duration_minutes} мин)" for s in services) if services else "Нет услуг"
        await callback.message.edit_text(
            f"{svc_list}\n\nВведите ID через запятую, например: 1,2 (или Пропустить)",
            reply_markup=get_skip_keyboard(),
        )
    elif current == AddEmployeeStates.services.state:
        data = await state.get_data()
        await state.clear()
        try:
            from src.app_context import get_repositories
            async with get_repositories() as repos:
                emp = await repos["employee"].create(
                    EmployeeCreate(
                        name=data["name"],
                        photo_file_id=data.get("photo_file_id"),
                        phone=data.get("phone"),
                        telegram_id=data.get("telegram_id"),
                    )
                )
            await callback.message.answer(f"✅ Сотрудник {emp.name} добавлен!")
        except IntegrityError:
            from src.app_context import get_repositories
            async with get_repositories() as repos:
                employees = await repos["employee"].get_all()
            await callback.message.answer(
                "❌ Сотрудник с таким Telegram ID уже есть. Используйте другой ID или добавьте через «Сотрудники» → редактирование.",
                reply_markup=get_employees_keyboard(employees),
            )

    elif current == EditEmployeeStates.photo.state:
        data = await state.get_data()
        emp_id = data.get("edit_emp_id")
        await state.clear()
        if emp_id:
            await _show_employee_card(callback, emp_id, "Пропущено")
        else:
            from src.app_context import get_repositories
            async with get_repositories() as repos:
                employees = await repos["employee"].get_all()
            await callback.message.answer("Пропущено", reply_markup=get_employees_keyboard(employees))
    elif current == EditServiceStates.price.state:
        data = await state.get_data()
        svc_id = data["edit_svc_id"]
        await state.clear()
        from src.app_context import get_repositories
        async with get_repositories() as repos:
            await repos["service"].update(svc_id, price=None)
            services = await repos["service"].get_all()
        await callback.message.answer("✅ Цена сброшена", reply_markup=get_services_keyboard(services))
    elif current == AddServiceStates.price.state:
        data = await state.get_data()
        await state.clear()
        from src.app_context import get_repositories
        async with get_repositories() as repos:
            svc = await repos["service"].create(
                ServiceCreate(
                    name=data["name"],
                    duration_minutes=data["duration_minutes"],
                    price=None,
                )
            )
        await callback.message.answer(f"✅ Услуга {svc.name} добавлена!")
    else:
        await callback.answer()
        return
    await callback.answer()


@router.message(AddEmployeeStates.photo, F.text == "/skip")
async def admin_emp_skip_photo(message: Message, state: FSMContext, role: str):
    if not is_admin(role):
        return
    await state.set_state(AddEmployeeStates.phone)
    await message.answer("Введите телефон:", reply_markup=get_skip_keyboard())


@router.message(AddEmployeeStates.phone, F.text)
async def admin_emp_add_phone(message: Message, state: FSMContext, role: str):
    if not is_admin(role):
        return
    raw = message.text.strip()
    phone = None if raw == "/skip" else raw
    if phone:
        digits = "".join(c for c in phone if c.isdigit())
        if len(digits) < 10 or len(digits) > 15:
            await message.answer("Введите номер (10–15 цифр). Любой формат: +998..., 8 999..., через пробел — или нажмите Пропустить.")
            return
    await state.update_data(phone=phone)
    await state.set_state(AddEmployeeStates.telegram_id)
    await message.answer("Введите Telegram ID сотрудника:", reply_markup=get_skip_keyboard())


@router.message(AddEmployeeStates.telegram_id, F.text)
async def admin_emp_add_tgid(message: Message, state: FSMContext, role: str):
    if not is_admin(role):
        return
    tg_id = None
    if message.text.strip() != "/skip":
        try:
            tg_id = int(message.text.strip())
            if not 5 <= len(str(tg_id)) <= 15:
                raise ValueError("Invalid length")
        except ValueError:
            await message.answer("Введите числовой ID (5–15 цифр) или нажмите Пропустить:")
            return
    await state.update_data(telegram_id=tg_id)
    await state.set_state(AddEmployeeStates.services)
    from src.app_context import get_repositories
    async with get_repositories() as repos:
        services = await repos["service"].get_all()
    svc_list = "\n".join(f"{s.id}. {s.name} ({s.duration_minutes} мин)" for s in services) if services else "Нет услуг"
    await message.answer(
        f"{svc_list}\n\nВведите ID через запятую, например: 1,2 (или Пропустить)",
        reply_markup=get_skip_keyboard(),
    )


@router.message(AddEmployeeStates.services, F.text)
async def admin_emp_add_services(message: Message, state: FSMContext, role: str):
    if not is_admin(role):
        return
    service_ids = []
    if message.text.strip() != "/skip":
        for part in message.text.strip().split(","):
            try:
                service_ids.append(int(part.strip()))
            except ValueError:
                pass
        from src.app_context import get_repositories
        async with get_repositories() as repos:
            all_services = await repos["service"].get_all()
            valid_ids = {s.id for s in all_services}
        invalid = [i for i in service_ids if i not in valid_ids]
        if invalid:
            avail = ", ".join(str(s.id) for s in all_services) if all_services else "нет"
            await message.answer(f"Услуги с ID {invalid} не найдены. Доступные: {avail}")
            return
    data = await state.get_data()
    await state.clear()

    try:
        from src.app_context import get_repositories
        async with get_repositories() as repos:
            emp = await repos["employee"].create(
                EmployeeCreate(
                    name=data["name"],
                    photo_file_id=data.get("photo_file_id"),
                    phone=data.get("phone"),
                    telegram_id=data.get("telegram_id"),
                )
            )
            if service_ids:
                await repos["employee"].set_services(emp.id, service_ids)
        await message.answer(f"✅ Сотрудник {emp.name} добавлен!")
    except IntegrityError:
        from src.app_context import get_repositories
        async with get_repositories() as repos:
            employees = await repos["employee"].get_all()
        await message.answer(
            "❌ Сотрудник с таким Telegram ID уже есть. Используйте другой ID или добавьте через «Сотрудники» → редактирование.",
            reply_markup=get_employees_keyboard(employees),
        )


def _format_employee_caption(emp) -> str:
    meta = emp.metadata if emp.metadata else {}
    meta_str = ", ".join(f"{k}: {v}" for k, v in meta.items()) if meta else "—"
    return (
        f"👤 {emp.name}\n"
        f"───────────────\n"
        f"📞 Телефон: {emp.phone or '—'}\n"
        f"🆔 TG ID: {emp.telegram_id or '—'}\n"
        f"📋 Метаданные: {meta_str}\n"
        f"───────────────\n"
        f"Выберите, что изменить:"
    )


# --- Edit Employee ---
@router.callback_query(F.data.startswith("admin:emp_edit:"))
async def admin_emp_edit(callback: CallbackQuery, role: str):
    if not is_admin(role):
        await callback.answer("Нет доступа")
        return
    parts = callback.data.split(":")
    emp_id = int(parts[-1])
    from src.app_context import get_repositories
    async with get_repositories() as repos:
        emp = await repos["employee"].get_by_id(emp_id)
        if not emp:
            await callback.answer("Сотрудник не найден")
            return
    caption = _format_employee_caption(emp)
    is_mgr = await repos["manager"].is_manager(emp.telegram_id) if emp.telegram_id else False
    keyboard = get_edit_employee_keyboard(emp_id, is_already_manager=is_mgr, has_telegram_id=bool(emp.telegram_id))
    if emp.photo_file_id:
        await callback.message.delete()
        await callback.message.answer_photo(
            photo=emp.photo_file_id,
            caption=caption,
            reply_markup=keyboard,
        )
    else:
        await callback.message.edit_text(caption, reply_markup=keyboard)
    await callback.answer()


@router.callback_query(F.data.startswith("admin:emp_add_manager:"))
async def admin_emp_add_manager(callback: CallbackQuery, role: str):
    if not is_admin(role):
        await callback.answer("Нет доступа")
        return
    emp_id = int(callback.data.split(":")[-1])
    from src.app_context import get_repositories
    async with get_repositories() as repos:
        emp = await repos["employee"].get_by_id(emp_id)
        if not emp or not emp.telegram_id:
            await callback.answer("У сотрудника нет Telegram ID")
            return
        if await repos["manager"].is_manager(emp.telegram_id):
            await callback.answer("Уже менеджер")
            return
        try:
            await repos["manager"].create(ManagerCreate(telegram_id=emp.telegram_id))
        except IntegrityError:
            await callback.answer("Уже менеджер")
            return
    is_mgr = True
    keyboard = get_edit_employee_keyboard(emp_id, is_already_manager=is_mgr, has_telegram_id=True)
    await _edit_message_or_caption(
        callback.message,
        f"✅ {emp.name} добавлен как менеджер маркета.\n\n" + _format_employee_caption(emp),
        reply_markup=keyboard,
    )
    await callback.answer()


@router.callback_query(F.data == "admin:emp_back")
async def admin_emp_back(callback: CallbackQuery, role: str):
    """Return from employee detail to employees list."""
    if not is_admin(role):
        await callback.answer("Нет доступа")
        return
    await callback.message.delete()
    from src.app_context import get_repositories
    async with get_repositories() as repos:
        employees = await repos["employee"].get_all()
    await callback.message.answer(
        "👥 Сотрудники\n───────────────\nВыберите действие:",
        reply_markup=get_employees_keyboard(employees),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("admin:emp_edit_name:"))
async def admin_emp_edit_name_start(callback: CallbackQuery, role: str, state: FSMContext):
    if not is_admin(role):
        await callback.answer("Нет доступа")
        return
    emp_id = int(callback.data.split(":")[-1])
    await state.update_data(edit_emp_id=emp_id)
    await state.set_state(EditEmployeeStates.name)
    await _edit_message_or_caption(
        callback.message,
        "Введите новое имя сотрудника:",
        reply_markup=get_cancel_keyboard(),
    )
    await callback.answer()


async def _show_employee_card(message_or_callback, emp_id: int, prefix: str = ""):
    """Show employee card (photo + metadata) after edit. Returns to employee detail."""
    from src.app_context import get_repositories
    async with get_repositories() as repos:
        emp = await repos["employee"].get_by_id(emp_id)
        if not emp:
            return
        is_mgr = await repos["manager"].is_manager(emp.telegram_id) if emp.telegram_id else False
    caption = _format_employee_caption(emp)
    keyboard = get_edit_employee_keyboard(emp_id, is_already_manager=is_mgr, has_telegram_id=bool(emp.telegram_id))
    target = message_or_callback.message if hasattr(message_or_callback, "message") else message_or_callback
    if emp.photo_file_id:
        await target.answer_photo(
            photo=emp.photo_file_id,
            caption=f"{prefix}\n\n{caption}" if prefix else caption,
            reply_markup=keyboard,
        )
    else:
        await target.answer(f"{prefix}\n\n{caption}" if prefix else caption, reply_markup=keyboard)


@router.message(EditEmployeeStates.name, F.text)
async def admin_emp_edit_name_val(message: Message, state: FSMContext, role: str):
    if not is_admin(role):
        return
    name = message.text.strip()
    if len(name) < 2 or len(name) > 100:
        await message.answer("Имя должно быть от 2 до 100 символов.")
        return
    data = await state.get_data()
    emp_id = data["edit_emp_id"]
    await state.clear()
    from src.app_context import get_repositories
    async with get_repositories() as repos:
        emp = await repos["employee"].update(emp_id, name=name)
    await _show_employee_card(message, emp_id, f"✅ Имя обновлено: {emp.name}")


@router.callback_query(F.data.startswith("admin:emp_edit_phone:"))
async def admin_emp_edit_phone_start(callback: CallbackQuery, role: str, state: FSMContext):
    if not is_admin(role):
        await callback.answer("Нет доступа")
        return
    emp_id = int(callback.data.split(":")[-1])
    await state.update_data(edit_emp_id=emp_id)
    await state.set_state(EditEmployeeStates.phone)
    await _edit_message_or_caption(
        callback.message,
        "Введите телефон или нажмите Пропустить:",
        reply_markup=get_skip_keyboard(),
    )
    await callback.answer()


@router.message(EditEmployeeStates.phone, F.text)
async def admin_emp_edit_phone_val(message: Message, state: FSMContext, role: str):
    if not is_admin(role):
        return
    raw = message.text.strip()
    phone = None if raw == "/skip" else raw
    if phone:
        digits = "".join(c for c in phone if c.isdigit())
        if len(digits) < 10 or len(digits) > 15:
            await message.answer("Введите номер (10–15 цифр). Любой формат: +998..., 8 999..., через пробел — или нажмите Пропустить.")
            return
    data = await state.get_data()
    emp_id = data["edit_emp_id"]
    await state.clear()
    from src.app_context import get_repositories
    async with get_repositories() as repos:
        await repos["employee"].update(emp_id, phone=phone)
    await _show_employee_card(message, emp_id, "✅ Телефон обновлён")


@router.callback_query(F.data.startswith("admin:emp_edit_photo:"))
async def admin_emp_edit_photo_start(callback: CallbackQuery, role: str, state: FSMContext):
    if not is_admin(role):
        await callback.answer("Нет доступа")
        return
    emp_id = int(callback.data.split(":")[-1])
    await state.update_data(edit_emp_id=emp_id)
    await state.set_state(EditEmployeeStates.photo)
    await _edit_message_or_caption(
        callback.message,
        "Отправьте новое фото или нажмите Пропустить:",
        reply_markup=get_skip_keyboard(),
    )
    await callback.answer()


@router.message(EditEmployeeStates.photo, F.photo)
async def admin_emp_edit_photo_val(message: Message, state: FSMContext, role: str):
    if not is_admin(role):
        return
    data = await state.get_data()
    emp_id = data["edit_emp_id"]
    await state.clear()
    from src.app_context import get_repositories
    async with get_repositories() as repos:
        await repos["employee"].update(emp_id, photo_file_id=message.photo[-1].file_id)
    await _show_employee_card(message, emp_id, "✅ Фото обновлено")


@router.callback_query(F.data.startswith("admin:emp_edit_services:"))
async def admin_emp_edit_services_start(callback: CallbackQuery, role: str, state: FSMContext):
    if not is_admin(role):
        await callback.answer("Нет доступа")
        return
    emp_id = int(callback.data.split(":")[-1])
    from src.app_context import get_repositories
    async with get_repositories() as repos:
        services = await repos["service"].get_all()
        emp_services = await repos["employee"].get_services(emp_id)
    selected = [s.id for s in emp_services] if emp_services else []
    await state.set_state(EditEmployeeStates.services)
    await state.update_data(edit_emp_id=emp_id, edit_svc_selected=selected)
    await _edit_message_or_caption(
        callback.message,
        "Выберите услуги (нажмите для переключения), затем «Готово»:",
        reply_markup=get_services_select_keyboard(services, selected, emp_id),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("admin:svc_toggle:"))
async def admin_svc_toggle(callback: CallbackQuery, role: str, state: FSMContext):
    if not is_admin(role):
        await callback.answer("Нет доступа")
        return
    parts = callback.data.split(":")
    emp_id = int(parts[2])
    svc_id = int(parts[3])
    data = await state.get_data()
    selected: list[int] = list(data.get("edit_svc_selected", []))
    if svc_id in selected:
        selected.remove(svc_id)
    else:
        selected.append(svc_id)
    await state.update_data(edit_svc_selected=selected)
    from src.app_context import get_repositories
    async with get_repositories() as repos:
        services = await repos["service"].get_all()
    await callback.message.edit_reply_markup(
        reply_markup=get_services_select_keyboard(services, selected, emp_id),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("admin:svc_done:"))
async def admin_svc_done(callback: CallbackQuery, role: str, state: FSMContext):
    if not is_admin(role):
        await callback.answer("Нет доступа")
        return
    emp_id = int(callback.data.split(":")[-1])
    data = await state.get_data()
    selected = data.get("edit_svc_selected", [])
    await state.clear()
    from src.app_context import get_repositories
    async with get_repositories() as repos:
        await repos["employee"].set_services(emp_id, selected)
    await callback.message.delete()
    await _show_employee_card(callback, emp_id, "✅ Услуги обновлены")
    await callback.answer()


# --- Delete Employee (confirmation) ---
@router.callback_query(F.data.startswith("admin:emp_del:"))
async def admin_emp_del(callback: CallbackQuery, role: str):
    if not is_admin(role):
        await callback.answer("Нет доступа")
        return
    emp_id = int(callback.data.split(":")[-1])
    from src.app_context import get_repositories
    async with get_repositories() as repos:
        emp = await repos["employee"].get_by_id(emp_id)
        if not emp:
            await callback.answer("Сотрудник не найден")
            return
    await callback.message.edit_text(
        f"Удалить сотрудника «{emp.name}»?",
        reply_markup=get_confirm_delete_employee_keyboard(emp_id, emp.name),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("admin:emp_del_confirm:"))
async def admin_emp_del_confirm(callback: CallbackQuery, role: str):
    if not is_admin(role):
        await callback.answer("Нет доступа")
        return
    emp_id = int(callback.data.split(":")[-1])
    from src.app_context import get_repositories
    async with get_repositories() as repos:
        await repos["employee"].delete(emp_id)
        employees = await repos["employee"].get_all()
    await callback.answer("Сотрудник удалён")
    await callback.message.edit_text(
        "👥 Сотрудники\n───────────────\nВыберите действие:",
        reply_markup=get_employees_keyboard(employees),
    )


@router.callback_query(F.data == "admin:emp_del_cancel")
async def admin_emp_del_cancel(callback: CallbackQuery, role: str):
    if not is_admin(role):
        await callback.answer("Нет доступа")
        return
    from src.app_context import get_repositories
    async with get_repositories() as repos:
        employees = await repos["employee"].get_all()
    await callback.message.edit_text(
        "👥 Сотрудники\n───────────────\nВыберите действие:",
        reply_markup=get_employees_keyboard(employees),
    )
    await callback.answer()


# --- Add Service ---
@router.callback_query(F.data == "admin:svc_add")
async def admin_svc_add_start(callback: CallbackQuery, role: str, state: FSMContext):
    if not is_admin(role):
        await callback.answer("Нет доступа")
        return
    await state.set_state(AddServiceStates.name)
    await callback.message.edit_text(
        "Добавление услуги. Введите название:",
        reply_markup=get_cancel_keyboard(),
    )
    await callback.answer()


@router.message(AddServiceStates.name, F.text)
async def admin_svc_add_name(message: Message, state: FSMContext, role: str):
    if not is_admin(role):
        return
    name = message.text.strip()
    if len(name) < 2 or len(name) > 100:
        await message.answer("Название должно быть от 2 до 100 символов.")
        return
    await state.update_data(name=name)
    await state.set_state(AddServiceStates.duration)
    await message.answer("Введите длительность в минутах:")


@router.message(AddServiceStates.duration, F.text)
async def admin_svc_add_duration(message: Message, state: FSMContext, role: str):
    if not is_admin(role):
        return
    try:
        duration = int(message.text.strip())
        if not 5 <= duration <= 480:
            raise ValueError("Must be 5–480")
    except ValueError:
        await message.answer("Введите число от 5 до 480 (минут):")
        return
    await state.update_data(duration_minutes=duration)
    await state.set_state(AddServiceStates.price)
    await message.answer("Введите цену (число):", reply_markup=get_skip_keyboard())


@router.message(AddServiceStates.price, F.text)
async def admin_svc_add_price(message: Message, state: FSMContext, role: str):
    if not is_admin(role):
        return
    price = None
    if message.text.strip() != "/skip":
        try:
            price = int(message.text.strip())
            if price < 0:
                raise ValueError("Must be >= 0")
        except ValueError:
            await message.answer("Введите число ≥ 0 или нажмите Пропустить:")
            return
    data = await state.get_data()
    await state.clear()

    from src.app_context import get_repositories
    async with get_repositories() as repos:
        svc = await repos["service"].create(
            ServiceCreate(
                name=data["name"],
                duration_minutes=data["duration_minutes"],
                price=price,
            )
        )
    await message.answer(f"Услуга {svc.name} добавлена!")


# --- Edit Service ---
@router.callback_query(F.data.startswith("admin:svc_edit:"))
async def admin_svc_edit(callback: CallbackQuery, role: str):
    if not is_admin(role):
        await callback.answer("Нет доступа")
        return
    parts = callback.data.split(":")
    svc_id = int(parts[-1])
    from src.app_context import get_repositories
    async with get_repositories() as repos:
        svc = await repos["service"].get_by_id(svc_id)
        if not svc:
            await callback.answer("Услуга не найдена")
            return
    text = (
        f"✂️ Услуга: {svc.name}\n"
        f"───────────────\n"
        f"Длительность: {svc.duration_minutes} мин\n"
        f"Цена: {svc.price or '—'}\n"
        f"───────────────\n"
        f"Выберите, что изменить:"
    )
    await callback.message.edit_text(text, reply_markup=get_edit_service_keyboard(svc_id))
    await callback.answer()


@router.callback_query(F.data.startswith("admin:svc_edit_name:"))
async def admin_svc_edit_name_start(callback: CallbackQuery, role: str, state: FSMContext):
    if not is_admin(role):
        await callback.answer("Нет доступа")
        return
    svc_id = int(callback.data.split(":")[-1])
    await state.update_data(edit_svc_id=svc_id)
    await state.set_state(EditServiceStates.name)
    await callback.message.edit_text(
        "Введите новое название услуги:",
        reply_markup=get_cancel_keyboard(),
    )
    await callback.answer()


@router.message(EditServiceStates.name, F.text)
async def admin_svc_edit_name_val(message: Message, state: FSMContext, role: str):
    if not is_admin(role):
        return
    name = message.text.strip()
    if len(name) < 2 or len(name) > 100:
        await message.answer("Название должно быть от 2 до 100 символов.")
        return
    data = await state.get_data()
    svc_id = data["edit_svc_id"]
    await state.clear()
    from src.app_context import get_repositories
    async with get_repositories() as repos:
        svc = await repos["service"].update(svc_id, name=name)
        services = await repos["service"].get_all()
    await message.answer(f"✅ Название обновлено: {svc.name}", reply_markup=get_services_keyboard(services))


@router.callback_query(F.data.startswith("admin:svc_edit_duration:"))
async def admin_svc_edit_duration_start(callback: CallbackQuery, role: str, state: FSMContext):
    if not is_admin(role):
        await callback.answer("Нет доступа")
        return
    svc_id = int(callback.data.split(":")[-1])
    await state.update_data(edit_svc_id=svc_id)
    await state.set_state(EditServiceStates.duration)
    await callback.message.edit_text(
        "Введите длительность в минутах (5–480):",
        reply_markup=get_cancel_keyboard(),
    )
    await callback.answer()


@router.message(EditServiceStates.duration, F.text)
async def admin_svc_edit_duration_val(message: Message, state: FSMContext, role: str):
    if not is_admin(role):
        return
    try:
        duration = int(message.text.strip())
        if not 5 <= duration <= 480:
            raise ValueError("Must be 5–480")
    except ValueError:
        await message.answer("Введите число от 5 до 480 (минут):")
        return
    data = await state.get_data()
    svc_id = data["edit_svc_id"]
    await state.clear()
    from src.app_context import get_repositories
    async with get_repositories() as repos:
        svc = await repos["service"].update(svc_id, duration_minutes=duration)
        services = await repos["service"].get_all()
    await message.answer(f"✅ Длительность обновлена: {duration} мин", reply_markup=get_services_keyboard(services))


@router.callback_query(F.data.startswith("admin:svc_edit_price:"))
async def admin_svc_edit_price_start(callback: CallbackQuery, role: str, state: FSMContext):
    if not is_admin(role):
        await callback.answer("Нет доступа")
        return
    svc_id = int(callback.data.split(":")[-1])
    await state.update_data(edit_svc_id=svc_id)
    await state.set_state(EditServiceStates.price)
    await callback.message.edit_text(
        "Введите цену (число ≥ 0) или нажмите Пропустить:",
        reply_markup=get_skip_keyboard(),
    )
    await callback.answer()


@router.message(EditServiceStates.price, F.text)
async def admin_svc_edit_price_val(message: Message, state: FSMContext, role: str):
    if not is_admin(role):
        return
    price = None
    if message.text.strip() != "/skip":
        try:
            price = int(message.text.strip())
            if price < 0:
                raise ValueError("Must be >= 0")
        except ValueError:
            await message.answer("Введите число ≥ 0 или нажмите Пропустить:")
            return
    data = await state.get_data()
    svc_id = data["edit_svc_id"]
    await state.clear()
    from src.app_context import get_repositories
    async with get_repositories() as repos:
        await repos["service"].update(svc_id, price=price)
        services = await repos["service"].get_all()
    await message.answer("✅ Цена обновлена", reply_markup=get_services_keyboard(services))


# --- Delete Service (confirmation) ---
@router.callback_query(F.data.startswith("admin:svc_del:"))
async def admin_svc_del(callback: CallbackQuery, role: str):
    if not is_admin(role):
        await callback.answer("Нет доступа")
        return
    svc_id = int(callback.data.split(":")[-1])
    from src.app_context import get_repositories
    async with get_repositories() as repos:
        svc = await repos["service"].get_by_id(svc_id)
        if not svc:
            await callback.answer("Услуга не найдена")
            return
    await callback.message.edit_text(
        f"Удалить услугу «{svc.name}»?",
        reply_markup=get_confirm_delete_service_keyboard(svc_id, svc.name),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("admin:svc_del_confirm:"))
async def admin_svc_del_confirm(callback: CallbackQuery, role: str):
    if not is_admin(role):
        await callback.answer("Нет доступа")
        return
    svc_id = int(callback.data.split(":")[-1])
    from src.app_context import get_repositories
    async with get_repositories() as repos:
        await repos["service"].delete(svc_id)
        services = await repos["service"].get_all()
    await callback.answer("Услуга удалена")
    await callback.message.edit_text(
        "✂️ Услуги\n───────────────\nВыберите действие:",
        reply_markup=get_services_keyboard(services),
    )


@router.callback_query(F.data == "admin:svc_del_cancel")
async def admin_svc_del_cancel(callback: CallbackQuery, role: str):
    if not is_admin(role):
        await callback.answer("Нет доступа")
        return
    from src.app_context import get_repositories
    async with get_repositories() as repos:
        services = await repos["service"].get_all()
    await callback.message.edit_text(
        "✂️ Услуги\n───────────────\nВыберите действие:",
        reply_markup=get_services_keyboard(services),
    )
    await callback.answer()


# --- Settings: Work hours ---
@router.callback_query(F.data == "admin:set_work_hours")
async def admin_set_work_start(callback: CallbackQuery, role: str, state: FSMContext):
    if not is_admin(role):
        await callback.answer("Нет доступа")
        return
    await state.set_state(SettingsStates.work_start)
    await callback.message.edit_text(
        "⚙️ Настройки\n───────────────\nВыберите время начала работы:",
        reply_markup=get_work_hours_keyboard("start"),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("admin:set_start:"))
async def admin_set_start_cb(callback: CallbackQuery, role: str, state: FSMContext):
    if not is_admin(role):
        await callback.answer("Нет доступа")
        return
    t = callback.data.split(":")[-1]
    await state.update_data(work_start=t)
    await state.set_state(SettingsStates.work_end)
    await callback.message.edit_text(
        "⚙️ Настройки\n───────────────\nВыберите время окончания работы:",
        reply_markup=get_work_hours_keyboard("end"),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("admin:set_end:"))
async def admin_set_end_cb(callback: CallbackQuery, role: str, state: FSMContext):
    if not is_admin(role):
        await callback.answer("Нет доступа")
        return
    t = callback.data.split(":")[-1]
    data = await state.get_data()
    work_start = data.get("work_start", "09:00")
    if work_start and t and work_start >= t:
        await callback.answer("Время окончания должно быть позже начала")
        return
    await state.update_data(work_end=t)
    await state.set_state(SettingsStates.slot_step)
    await callback.message.edit_text(
        "Введите шаг слотов в минутах (1–60):",
        reply_markup=get_cancel_keyboard(),
    )
    await callback.answer()


@router.message(SettingsStates.slot_step, F.text)
async def admin_set_slot_step_val(message: Message, state: FSMContext, role: str):
    if not is_admin(role):
        return
    try:
        step = int(message.text.strip())
        if not 1 <= step <= 60:
            raise ValueError("Must be 1–60")
    except ValueError:
        await message.answer("Введите число от 1 до 60:")
        return
    data = await state.get_data()
    await state.clear()

    from src.app_context import get_repositories
    async with get_repositories() as repos:
        await repos["settings"].update(
            ShopSettingsUpdate(
                work_start=data["work_start"],
                work_end=data["work_end"],
                slot_step_minutes=step,
            )
        )
    await message.answer("Настройки сохранены!")


# --- Cancel ---
@router.callback_query(F.data == "admin:cancel")
async def admin_cancel(callback: CallbackQuery, state: FSMContext, role: str):
    if not is_admin(role):
        await callback.answer("Нет доступа")
        return
    current = await state.get_state()
    await state.clear()
    if current == AddManagerStates.telegram_id.state:
        from src.app_context import get_repositories
        async with get_repositories() as repos:
            managers = await repos["manager"].get_all()
        await callback.message.edit_text(
            "🛒 Менеджеры маркета",
            reply_markup=get_managers_keyboard(managers),
        )
    else:
        await callback.message.edit_text(
            "🔧 Панель администратора",
            reply_markup=get_admin_menu_keyboard(),
        )
    await callback.answer()
