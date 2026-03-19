from fastapi import APIRouter

from src.app_context import get_repositories

router = APIRouter()


@router.get("")
async def get_settings():
    async with get_repositories() as repos:
        s = await repos["settings"].get_or_create_default()
    return {
        "work_start": s.work_start,
        "work_end": s.work_end,
        "slot_step_minutes": s.slot_step_minutes,
    }
