import logging
from datetime import datetime
from zoneinfo import ZoneInfo

from fastapi import APIRouter, HTTPException, Request, Depends
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from src.app_context import get_repositories, create_booking_service
from src.config import Settings
from src.core.models.booking import BookingCreate
from src.services.notifications import notify_booking_created
from src.web.auth import require_admin

logger = logging.getLogger(__name__)
router = APIRouter()


# --- Admin-only endpoints ---


@router.get("/admin")
async def admin_list_bookings(_admin_id: int = Depends(require_admin)):
    """List all bookings for admin WebApp. Sorted by datetime desc."""
    async with get_repositories() as repos:
        bookings = await repos["booking"].get_all()
        employees = {e.id: e for e in await repos["employee"].get_all()}
        services = {s.id: s for s in await repos["service"].get_all()}

    result = []
    for b in sorted(bookings, key=lambda x: x.datetime, reverse=True):
        emp = employees.get(b.employee_id)
        svc = services.get(b.service_id)
        result.append({
            "id": b.id,
            "datetime": b.datetime.isoformat() + "Z",
            "employee_id": b.employee_id,
            "employee_name": emp.name if emp else "?",
            "service_id": b.service_id,
            "service_name": svc.name if svc else "?",
            "service_price": svc.price if svc else None,
            "client_name": b.client_name,
            "client_phone": b.client_phone,
            "client_telegram_id": b.client_telegram_id,
        })
    return result


@router.post("/admin/{booking_id}/cancel")
async def admin_cancel_booking(booking_id: int, _admin_id: int = Depends(require_admin)):
    """Admin can cancel any booking."""
    async with get_repositories() as repos:
        service = create_booking_service(repos)
        ok = await service.cancel_booking(booking_id, telegram_id=None, admin_override=True)
    if not ok:
        raise HTTPException(404, "Запись не найдена")
    return {"success": True}


class CreateBookingRequest(BaseModel):
    employee_id: int
    service_id: int
    client_name: str
    client_phone: str
    client_telegram_id: int | None = None
    datetime: str  # ISO format


def _parse_datetime(s: str) -> datetime:
    """Parse ISO datetime. Returns naive UTC for DB storage.
    Frontend sends UTC via toISOString(); we store as naive UTC."""
    s = s.strip().replace("Z", "+00:00")
    try:
        dt = datetime.fromisoformat(s)
        return dt.replace(tzinfo=None) if dt.tzinfo else dt
    except ValueError:
        try:
            return datetime.strptime(s[:16], "%Y-%m-%dT%H:%M")
        except ValueError:
            raise HTTPException(400, "Неверный формат даты. Используйте 2024-03-15T14:30")


@router.get("/my")
async def get_my_booking(telegram_id: int):
    """Get active booking for user by telegram_id. Returns 404 if none."""
    async with get_repositories() as repos:
        service = create_booking_service(repos)
        booking = await service.get_active_booking_by_telegram_id(telegram_id)
    if not booking:
        raise HTTPException(404, "Нет активной записи")
    emp = None
    svc = None
    async with get_repositories() as repos:
        emp = await repos["employee"].get_by_id(booking.employee_id)
        svc = await repos["service"].get_by_id(booking.service_id)
    return {
        "id": booking.id,
        "employee_id": booking.employee_id,
        "employee_name": emp.name if emp else "?",
        "service_id": booking.service_id,
        "service_name": svc.name if svc else "?",
        "datetime": booking.datetime.isoformat() + "Z",
        "client_name": booking.client_name,
        "client_phone": booking.client_phone,
    }


@router.post("/{booking_id}/cancel")
async def cancel_booking(booking_id: int, telegram_id: int):
    """Cancel booking. Only allowed if client_telegram_id matches."""
    async with get_repositories() as repos:
        service = create_booking_service(repos)
        ok = await service.cancel_booking(booking_id, telegram_id)
    if not ok:
        raise HTTPException(403, "Не удалось отменить запись")
    return {"success": True}


@router.get("/slots")
async def get_busy_slots(employee_id: int, date: str):
    """Get busy time slots for an employee on a given date. Date format: YYYY-MM-DD"""
    try:
        dt = datetime.strptime(date[:10], "%Y-%m-%d")
    except ValueError:
        raise HTTPException(400, "Неверный формат даты. Используйте YYYY-MM-DD")
    async with get_repositories() as repos:
        service = create_booking_service(repos)
        busy = await service.get_busy_slots(employee_id, dt)
    return {"busy_slots": [t.isoformat() + "Z" for t in busy]}


@router.post("")
async def create_booking(req: CreateBookingRequest, request: Request):
    try:
        dt = _parse_datetime(req.datetime)
    except HTTPException:
        raise

    async with get_repositories() as repos:
        service = create_booking_service(repos)
        result = await service.create_booking(
            BookingCreate(
                employee_id=req.employee_id,
                service_id=req.service_id,
                client_name=req.client_name,
                client_phone=req.client_phone,
                client_telegram_id=req.client_telegram_id,
                datetime=dt,
            )
        )
        if "error" in result:
            if result["error"] == "active_booking_exists":
                return JSONResponse(
                    status_code=400,
                    content={
                        "error": "active_booking_exists",
                        "detail": "У вас уже есть активная запись. Сначала отмените её.",
                        "booking_id": result.get("booking_id"),
                    },
                )
            raise HTTPException(400, result["error"])

        booking = result["booking"]
        emp = await repos["employee"].get_by_id(booking.employee_id)
        svc = await repos["service"].get_by_id(booking.service_id)
        svc_name = svc.name if svc else "?"
        emp_name = emp.name if emp else "?"

    bot = getattr(request.app.state, "bot", None)
    if bot:
        try:
            # booking.datetime is UTC (naive); convert to shop timezone for display
            tz = ZoneInfo(Settings().reminder_timezone)
            dt_local = datetime(
                booking.datetime.year,
                booking.datetime.month,
                booking.datetime.day,
                booking.datetime.hour,
                booking.datetime.minute,
                tzinfo=ZoneInfo("UTC"),
            ).astimezone(tz)
            await notify_booking_created(
                bot,
                booking.id,
                booking.employee_id,
                emp_name,
                svc_name,
                booking.client_name,
                booking.client_phone,
                booking.client_telegram_id,
                dt_local.strftime("%d.%m.%Y %H:%M"),
            )
        except Exception as e:
            logger.exception("Failed to send booking notifications: %s", e)

    return {"booking_id": booking.id, "success": True}
