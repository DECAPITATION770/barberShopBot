from pydantic import BaseModel


class Manager(BaseModel):
    id: int
    telegram_id: int

    class Config:
        from_attributes = True


class ManagerCreate(BaseModel):
    telegram_id: int
