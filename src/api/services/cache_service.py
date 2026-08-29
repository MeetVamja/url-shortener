"""Redis cache with read-through pattern, rate limiting, and atomic counters."""
import logging
import time
from typing import Optional
import redis.asyncio as redis
from src.api.config import settings

logger = logging.getLogger(__name__)

class CacheService:
    def __init__(self):
        self.client: Optional[redis.Redis] = None
        self.ttl = settings.REDIS_CACHE_TTL

    async def connect(self):
        self.client = redis.from_url(settings.REDIS_URL, max_connections=settings.REDIS_MAX_CONNECTIONS, decode_responses=True)
        await self.client.ping()
        logger.info("Redis connected")

    async def disconnect(self):
        if self.client:
            await self.client.close()

    # ── URL Cache ────────────────────────────────────
    async def get_url(self, short_code: str) -> Optional[str]:
        try:
            cached = await self.client.get(f"url:{short_code}")
            if cached:
                logger.debug(f"Cache HIT: {short_code}")
            return cached
        except redis.RedisError as e:
            logger.error(f"Redis get error: {e}")
            return None

    async def set_url(self, short_code: str, original_url: str, ttl: Optional[int] = None):
        try:
            await self.client.setex(f"url:{short_code}", ttl or self.ttl, original_url)
        except redis.RedisError as e:
            logger.error(f"Redis set error: {e}")

    async def delete_url(self, short_code: str):
        try:
            await self.client.delete(f"url:{short_code}")
        except redis.RedisError as e:
            logger.error(f"Redis delete error: {e}")

    # ── Sliding Window Rate Limiter ──────────────────
    async def check_rate_limit(self, key: str, max_requests: int, window_seconds: int) -> tuple[bool, int]:
        """Sliding window rate limiter using Redis sorted sets.
        Returns (allowed: bool, remaining: int)."""
        now = time.time()
        window_start = now - window_seconds
        pipe = self.client.pipeline()
        pipe.zremrangebyscore(key, 0, window_start)
        pipe.zcard(key)
        pipe.zadd(key, {str(now): now})
        pipe.expire(key, window_seconds)
        results = await pipe.execute()
        count = results[1]
        remaining = max(0, max_requests - count)
        return count < max_requests, remaining

    # ── Atomic Counter ───────────────────────────────
    async def increment_counter(self) -> int:
        return await self.client.incr("global:url_counter")

    async def is_healthy(self) -> bool:
        try:
            await self.client.ping()
            return True
        except Exception:
            return False
