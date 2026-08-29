"""URL Shortener at Scale — FastAPI Application."""
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from prometheus_fastapi_instrumentator import Instrumentator
from src.api.config import settings
from src.api.db.session import init_all_shards, close_all_shards
from src.api.services.cache_service import CacheService
from src.api.services.hash_service import HashService
from src.api.services.analytics_service import AnalyticsService
from src.api.routes import shorten, redirect, analytics, health
from src.api.middleware.rate_limiter import RateLimiterMiddleware
from src.api.middleware.request_id import RequestIDMiddleware

logging.basicConfig(level=logging.DEBUG if settings.DEBUG else logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s", datefmt="%H:%M:%S")
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting URL Shortener at Scale...")
    await init_all_shards()

    cache = CacheService()
    await cache.connect()
    app.state.cache = cache

    app.state.hash_service = HashService(
        bloom_size=settings.BLOOM_FILTER_SIZE,
        bloom_hashes=settings.BLOOM_FILTER_HASH_COUNT,
        shard_nodes=[f"shard_{i+1}" for i in range(settings.NUM_SHARDS)])

    analytics_svc = AnalyticsService()
    await analytics_svc.start()
    app.state.analytics = analytics_svc

    logger.info(f"Ready at {settings.BASE_URL} | Docs: {settings.BASE_URL}/docs")
    yield

    await analytics_svc.stop()
    await cache.disconnect()
    await close_all_shards()

app = FastAPI(title="URL Shortener at Scale",
    description="High-throughput URL shortener with C++ performance modules, sharding, caching, rate limiting, and Kafka analytics.",
    version="1.0.0", lifespan=lifespan)

app.add_middleware(RequestIDMiddleware)
app.add_middleware(RateLimiterMiddleware)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

Instrumentator().instrument(app).expose(app)

app.include_router(health.router)
app.include_router(redirect.router)
app.include_router(shorten.router, prefix="/api/v1")
app.include_router(analytics.router, prefix="/api/v1")
