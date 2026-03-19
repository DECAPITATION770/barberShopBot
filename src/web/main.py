import logging
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from src.web.routes import barbers, bookings, settings, products

logger = logging.getLogger(__name__)

app = FastAPI(title="Barbershop WebApp API")


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled exception: %s", exc)
    return JSONResponse(
        status_code=500,
        content={"detail": str(exc)},
    )

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/bot-info")
async def get_bot_info(request: Request):
    """Return bot username for contact links. Uses config or getMe."""
    from src.config import Settings
    settings = Settings()
    if settings.bot_username:
        return {"username": settings.bot_username}
    bot = getattr(request.app.state, "bot", None)
    if bot:
        try:
            me = await bot.get_me()
            return {"username": me.username or ""}
        except Exception:
            pass
    return {"username": ""}


app.include_router(barbers.router, prefix="/api/barbers", tags=["barbers"])
app.include_router(bookings.router, prefix="/api/bookings", tags=["bookings"])
app.include_router(settings.router, prefix="/api/settings", tags=["settings"])
app.include_router(products.router, prefix="/api/products", tags=["products"])

# Serve static WebApp if built (static/ or webapp/dist/)
root = Path(__file__).parent.parent.parent
static_dir = root / "static"
webapp_dist = root / "webapp" / "dist"
if static_dir.exists():
    app.mount("/", StaticFiles(directory=str(static_dir), html=True), name="static")
elif webapp_dist.exists():
    app.mount("/", StaticFiles(directory=str(webapp_dist), html=True), name="static")
