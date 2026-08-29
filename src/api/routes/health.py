"""Health check endpoints."""
from fastapi import APIRouter, Request
from sqlalchemy import text
from src.api.db.session import get_session_factory
from src.api.models.schemas import HealthResponse

router = APIRouter(tags=["health"])

@router.get("/health", response_model=HealthResponse)
async def health_check(request: Request):
    cache = request.app.state.cache
    analytics = request.app.state.analytics
    hs = request.app.state.hash_service

    redis_ok = await cache.is_healthy()
    kafka_ok = await analytics.is_healthy()

    db_ok = True
    try:
        factory = get_session_factory("shard_1")
        async with factory() as session:
            await session.execute(text("SELECT 1"))
    except Exception:
        db_ok = False

    status = "healthy" if (redis_ok and db_ok) else "degraded"
    return HealthResponse(
        status=status,
        redis="connected" if redis_ok else "disconnected",
        database="connected" if db_ok else "disconnected",
        kafka="connected" if kafka_ok else "disconnected",
        bloom_fpr=hs.get_bloom_fpr(),
        shard_distribution=hs.get_shard_distribution())

@router.get("/health/live")
async def liveness():
    return {"status": "alive"}

@router.get("/health/ready")
async def readiness(request: Request):
    return {"ready": await request.app.state.cache.is_healthy()}
