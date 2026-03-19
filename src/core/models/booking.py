from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class BookingBase(BaseModel):
    employee_id: int
    service_id: int
    client_name: str
    client_phone: str
    client_telegram_id: Optional[int] = None
    datetime: datetime


class Booking(BookingBase):
    id: int

    class Config:
        from_attributes = True


class BookingCreate(BookingBase):
    pass
