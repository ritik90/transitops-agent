from fastapi import APIRouter

from apps.api.schemas.health import HealthResponse
from src.core.config import settings

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def healthcheck() -> HealthResponse:
    return HealthResponse(
        status="ok",
        app=settings.app_name,
        environment=settings.app_env,
    )