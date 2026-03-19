from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo
from src.core.models.employee import Employee
from src.config import Settings
from src.core.models.service import Service
from src.core.models.manager import Manager


def get_admin_menu_keyboard() -> InlineKeyboardMarkup:
    settings = Settings()
    base_url = settings.webapp_url.rstrip("/")
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="👥 Сотрудники", callback_data="admin:employees")],
            [InlineKeyboardButton(text="✂️ Услуги", callback_data="admin:services")],
            [InlineKeyboardButton(text="🛒 Менеджеры маркета", callback_data="admin:managers")],
            [InlineKeyboardButton(text="📊 Статистика", callback_data="admin:stats")],
            [
                InlineKeyboardButton(
                    text="📅 Записи",
                    web_app=WebAppInfo(url=f"{base_url}/?mode=admin-bookings"),
                ),
                InlineKeyboardButton(text="📅 Кратко", callback_data="admin:bookings"),
            ],
            [InlineKeyboardButton(text="⚙️ Настройки", callback_data="admin:settings")],
        ]
    )


def get_managers_keyboard(managers: list[Manager]) -> InlineKeyboardMarkup:
    buttons = [
        [InlineKeyboardButton(text="➕ Добавить менеджера", callback_data="admin:mgr_add")],
    ]
    for m in managers:
        buttons.append([
            InlineKeyboardButton(text=f"🆔 {m.telegram_id}", callback_data=f"admin:mgr_info:{m.id}"),
            InlineKeyboardButton(text="🗑", callback_data=f"admin:mgr_del:{m.id}"),
        ])
    buttons.append([InlineKeyboardButton(text="◀️ Назад", callback_data="admin:menu")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_confirm_delete_manager_keyboard(mgr_id: int, telegram_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ Да, удалить", callback_data=f"admin:mgr_del_confirm:{mgr_id}"),
                InlineKeyboardButton(text="❌ Отмена", callback_data="admin:managers"),
            ],
        ]
    )


def get_employees_keyboard(employees: list[Employee]) -> InlineKeyboardMarkup:
    buttons = [
        [InlineKeyboardButton(text="➕ Добавить", callback_data="admin:emp_add")],
    ]
    for e in employees:
        buttons.append([
            InlineKeyboardButton(text=f"✏️ {e.name}", callback_data=f"admin:emp_edit:{e.id}"),
            InlineKeyboardButton(text="🗑", callback_data=f"admin:emp_del:{e.id}"),
        ])
    buttons.append([InlineKeyboardButton(text="◀️ Назад", callback_data="admin:menu")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_services_keyboard(services: list[Service]) -> InlineKeyboardMarkup:
    buttons = [
        [InlineKeyboardButton(text="➕ Добавить", callback_data="admin:svc_add")],
    ]
    for s in services:
        buttons.append([
            InlineKeyboardButton(text=f"#{s.id} {s.name} · {s.duration_minutes} мин", callback_data=f"admin:svc_edit:{s.id}"),
            InlineKeyboardButton(text="🗑", callback_data=f"admin:svc_del:{s.id}"),
        ])
    buttons.append([InlineKeyboardButton(text="◀️ Назад", callback_data="admin:menu")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_settings_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🕐 Часы работы", callback_data="admin:set_work_hours")],
            [InlineKeyboardButton(text="◀️ Назад", callback_data="admin:menu")],
        ]
    )


def get_work_hours_keyboard(mode: str = "start") -> InlineKeyboardMarkup:
    """mode: 'start' | 'end' — для начала или конца рабочего дня."""
    prefix = "admin:set_start:" if mode == "start" else "admin:set_end:"
    hours = [f"{h:02d}:00" for h in range(9, 22)]
    rows = []
    row = []
    for h in hours:
        row.append(InlineKeyboardButton(text=h, callback_data=prefix + h))
        if len(row) == 4:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    rows.append([InlineKeyboardButton(text="❌ Отмена", callback_data="admin:cancel")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def get_edit_employee_keyboard(emp_id: int, is_already_manager: bool = False, has_telegram_id: bool = True) -> InlineKeyboardMarkup:
    buttons = [
        [InlineKeyboardButton(text="✏️ Имя", callback_data=f"admin:emp_edit_name:{emp_id}")],
        [InlineKeyboardButton(text="📞 Телефон", callback_data=f"admin:emp_edit_phone:{emp_id}")],
        [InlineKeyboardButton(text="🖼 Фото", callback_data=f"admin:emp_edit_photo:{emp_id}")],
        [InlineKeyboardButton(text="✂️ Услуги", callback_data=f"admin:emp_edit_services:{emp_id}")],
    ]
    if has_telegram_id and not is_already_manager:
        buttons.append([InlineKeyboardButton(text="🛒 Сделать менеджером маркета", callback_data=f"admin:emp_add_manager:{emp_id}")])
    buttons.append([InlineKeyboardButton(text="◀️ Назад", callback_data="admin:emp_back")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_edit_service_keyboard(svc_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="✏️ Название", callback_data=f"admin:svc_edit_name:{svc_id}")],
            [InlineKeyboardButton(text="⏱ Длительность", callback_data=f"admin:svc_edit_duration:{svc_id}")],
            [InlineKeyboardButton(text="💰 Цена", callback_data=f"admin:svc_edit_price:{svc_id}")],
            [InlineKeyboardButton(text="◀️ Назад", callback_data="admin:services")],
        ]
    )


def get_bookings_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🔄 Обновить", callback_data="admin:bookings")],
            [InlineKeyboardButton(text="◀️ Назад", callback_data="admin:menu")],
        ]
    )


def get_services_select_keyboard(services: list[Service], selected_ids: list[int], emp_id: int) -> InlineKeyboardMarkup:
    """Чекбоксы для выбора услуг при добавлении/редактировании сотрудника."""
    buttons = []
    for s in services:
        mark = "✅" if s.id in selected_ids else "⬜"
        buttons.append([
            InlineKeyboardButton(
                text=f"{mark} #{s.id} {s.name}",
                callback_data=f"admin:svc_toggle:{emp_id}:{s.id}",
            )
        ])
    buttons.append([InlineKeyboardButton(text="✅ Готово", callback_data=f"admin:svc_done:{emp_id}")])
    buttons.append([InlineKeyboardButton(text="❌ Отмена", callback_data="admin:cancel")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_cancel_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="❌ Отмена", callback_data="admin:cancel")],
        ]
    )


def get_skip_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="⏭ Пропустить", callback_data="admin:skip")],
        ]
    )


def get_confirm_delete_employee_keyboard(emp_id: int, name: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ Да, удалить", callback_data=f"admin:emp_del_confirm:{emp_id}"),
                InlineKeyboardButton(text="❌ Отмена", callback_data="admin:emp_del_cancel"),
            ],
        ]
    )


def get_confirm_delete_service_keyboard(svc_id: int, name: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ Да, удалить", callback_data=f"admin:svc_del_confirm:{svc_id}"),
                InlineKeyboardButton(text="❌ Отмена", callback_data="admin:svc_del_cancel"),
            ],
        ]
    )
