"""GET /api/v1/analytics/{short_code} — Click analytics."""
from fastapi import APIRouter, Request, HTTPException
from src.api.models.schemas import AnalyticsResponse
from src.api.services.url_service import URLService

router = APIRouter(tags=["analytics"])

@router.get("/analytics/{short_code}", response_model=AnalyticsResponse)
async def get_analytics(short_code: str, request: Request):
    svc = URLService(cache=request.app.state.cache, hash_service=request.app.state.hash_service)
    result = await svc.get_analytics(short_code)
    if result is None:
        raise HTTPException(status_code=404, detail="Short URL not found")
    return AnalyticsResponse(**result)
