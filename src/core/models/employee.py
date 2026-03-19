from pydantic import BaseModel
from typing import Optional


class EmployeeBase(BaseModel):
    name: str
    photo_file_id: Optional[str] = None
    phone: Optional[str] = None
    metadata: Optional[dict] = None


class Employee(EmployeeBase):
    id: int
    telegram_id: Optional[int] = None

    class Config:
        from_attributes = True


class EmployeeCreate(EmployeeBase):
    telegram_id: Optional[int] = None
