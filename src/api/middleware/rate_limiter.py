"""Sliding window rate limiter middleware using Redis sorted sets."""
import logging
from typing import Callable
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
from src.api.config import settings

logger = logging.getLogger(__name__)

class RateLimiterMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        if request.url.path.startswith("/health") or request.url.path == "/metrics":
            return await call_next(request)

        client_ip = request.client.host if request.client else "unknown"
        try:
            cache = request.app.state.cache
            allowed, remaining = await cache.check_rate_limit(
                f"rate:ip:{client_ip}",
                settings.RATE_LIMIT_REQUESTS,
                settings.RATE_LIMIT_WINDOW_SECONDS)

            if not allowed:
                return JSONResponse(status_code=429,
                    content={"detail": "Too many requests"},
                    headers={"Retry-After": str(settings.RATE_LIMIT_WINDOW_SECONDS),
                             "X-RateLimit-Remaining": "0"})
        except Exception as e:
            logger.error(f"Rate limiter error: {e}")

        response = await call_next(request)
        response.headers["X-RateLimit-Limit"] = str(settings.RATE_LIMIT_REQUESTS)
        return response
