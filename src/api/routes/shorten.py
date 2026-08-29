"""POST /api/v1/shorten — Create short URL."""
import logging
from fastapi import APIRouter, Request, HTTPException
from src.api.config import settings
from src.api.models.schemas import ShortenRequest, ShortenResponse
from src.api.services.url_service import URLService

logger = logging.getLogger(__name__)
router = APIRouter(tags=["shorten"])

@router.post("/shorten", response_model=ShortenResponse, status_code=201)
async def create_short_url(body: ShortenRequest, request: Request):
    svc = URLService(cache=request.app.state.cache, hash_service=request.app.state.hash_service)
    try:
        result = await svc.create_short_url(
            original_url=str(body.url), custom_alias=body.custom_alias,
            expires_in_hours=body.expires_in_hours,
            creator_ip=request.client.host if request.client else None)
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")

    await request.app.state.analytics.track_creation(result["short_code"], result["original_url"])
    return ShortenResponse(short_code=result["short_code"],
        short_url=f"{settings.BASE_URL}/{result['short_code']}",
        original_url=result["original_url"],
        expires_at=result["expires_at"], created_at=result["created_at"])
