from pydantic import BaseModel
from typing import Optional


class ServiceBase(BaseModel):
    name: str
    duration_minutes: int
    price: Optional[int] = None


class Service(ServiceBase):
    id: int

    class Config:
        from_attributes = True


class ServiceCreate(ServiceBase):
    pass
