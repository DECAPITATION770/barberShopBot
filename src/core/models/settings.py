from pydantic import BaseModel
from typing import Optional


class ShopSettingsBase(BaseModel):
    work_start: str = "09:00"
    work_end: str = "21:00"
    slot_step_minutes: int = 15


class ShopSettings(ShopSettingsBase):
    id: int

    class Config:
        from_attributes = True


class ShopSettingsUpdate(BaseModel):
    work_start: Optional[str] = None
    work_end: Optional[str] = None
    slot_step_minutes: Optional[int] = None
