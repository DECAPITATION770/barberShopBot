from datetime import datetime
from pydantic import BaseModel
from typing import Optional


class ProductPhotoBase(BaseModel):
    file_id: str
    sort_order: int = 0


class ProductPhoto(ProductPhotoBase):
    id: int
    product_id: int

    class Config:
        from_attributes = True


class ProductPhotoCreate(ProductPhotoBase):
    product_id: int


class ProductBase(BaseModel):
    name: str
    description: Optional[str] = None
    price: int
    characteristics: Optional[dict] = None
    is_active: bool = True


class Product(ProductBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[int] = None
    characteristics: Optional[dict] = None
    is_active: Optional[bool] = None


class ProductWithPhotos(Product):
    photos: list[ProductPhoto] = []
