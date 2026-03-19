from abc import abstractmethod
from src.core.models.product import (
    Product,
    ProductWithPhotos,
    ProductCreate,
    ProductUpdate,
    ProductPhoto,
    ProductPhotoCreate,
)


class IProductRepository:
    @abstractmethod
    async def get_by_id(self, id: int) -> Product | None:
        pass

    @abstractmethod
    async def get_by_id_with_photos(self, id: int) -> ProductWithPhotos | None:
        pass

    @abstractmethod
    async def get_all(self, active_only: bool = False) -> list[Product]:
        pass

    @abstractmethod
    async def get_all_with_photos(self, active_only: bool = False) -> list[ProductWithPhotos]:
        pass

    @abstractmethod
    async def create(self, data: ProductCreate) -> Product:
        pass

    @abstractmethod
    async def update(self, id: int, data: ProductUpdate) -> Product | None:
        pass

    @abstractmethod
    async def delete(self, id: int) -> bool:
        pass

    @abstractmethod
    async def add_photo(self, data: ProductPhotoCreate) -> ProductPhoto:
        pass

    @abstractmethod
    async def delete_photo(self, photo_id: int) -> bool:
        pass

    @abstractmethod
    async def reorder_photos(self, product_id: int, photo_ids: list[int]) -> None:
        pass
