"""Pydantic request/response schemas."""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, HttpUrl

class ShortenRequest(BaseModel):
    url: HttpUrl = Field(..., description="The original URL to shorten")
    custom_alias: Optional[str] = Field(None, min_length=3, max_length=50, pattern=r"^[a-zA-Z0-9_-]+$")
    expires_in_hours: Optional[int] = Field(None, gt=0, le=8760)

class ShortenResponse(BaseModel):
    short_code: str
    short_url: str
    original_url: str
    expires_at: Optional[datetime] = None
    created_at: datetime

class AnalyticsResponse(BaseModel):
    short_code: str
    original_url: str
    total_clicks: int
    unique_visitors: int
    created_at: datetime
    expires_at: Optional[datetime] = None
    clicks_by_day: list[dict] = []
    top_referrers: list[dict] = []
    top_countries: list[dict] = []

class HealthResponse(BaseModel):
    status: str
    redis: str
    database: str
    kafka: str
    bloom_fpr: float
    shard_distribution: dict[str, float]
