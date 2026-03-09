from fastapi import FastAPI

from apps.api.routers.chat import router as chat_router
from apps.api.routers.health import router as health_router
from src.core.config import settings
from src.observability.logging import configure_logging, get_logger
from src.storage.db import init_db

configure_logging()
logger = get_logger(__name__)

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="Local-first agentic AI copilot for transit operations and journey planning.",
)

app.include_router(health_router)
app.include_router(chat_router)

@app.on_event("startup")
async def startup_event():
    init_db()

@app.on_event("startup")
async def startup_event() -> None:
    logger.info("startup", app=settings.app_name, env=settings.app_env)


@app.get("/")
async def root() -> dict:
    return {
        "message": "TransitOps Agent API is running",
        "docs": "/docs",
        "health": "/health",
        "chat": "/chat",
    }