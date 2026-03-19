"""In-memory cache of last photo file_id per manager (telegram_id)."""

_manager_last_photo: dict[int, str] = {}


def set_last_photo(telegram_id: int, file_id: str) -> None:
    _manager_last_photo[telegram_id] = file_id


def get_last_photo(telegram_id: int) -> str | None:
    return _manager_last_photo.get(telegram_id)
