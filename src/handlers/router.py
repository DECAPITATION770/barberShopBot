from aiogram import Router

from .client import router as client_router
from .admin import router as admin_router
from .employee import router as employee_router

router = Router()
router.include_router(admin_router)
router.include_router(client_router)
router.include_router(employee_router)
