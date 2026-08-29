"""GET /{short_code} — Redirect (hot path)."""
import logging
from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import RedirectResponse
from src.api.services.url_service import URLService

logger = logging.getLogger(__name__)
router = APIRouter(tags=["redirect"])

@router.get("/{short_code}", response_class=RedirectResponse, status_code=301)
async def redirect_to_url(short_code: str, request: Request):
    svc = URLService(cache=request.app.state.cache, hash_service=request.app.state.hash_service)
    original_url = await svc.resolve_url(short_code)
    if original_url is None:
        raise HTTPException(status_code=404, detail="Short URL not found or expired")

    await request.app.state.analytics.track_click(
        short_code=short_code,
        ip=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
        referrer=request.headers.get("referer"))
    return RedirectResponse(url=original_url, status_code=301)
