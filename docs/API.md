# API Documentation

## POST /api/v1/shorten
Create short URL. Body: `{"url": "...", "custom_alias": "...", "expires_in_hours": 24}`
Response (201): `{"short_code": "...", "short_url": "...", "original_url": "...", "created_at": "..."}`

## GET /{short_code}
301 redirect to original URL. 404 if not found/expired.

## GET /api/v1/analytics/{short_code}
Click analytics: total_clicks, unique_visitors, clicks_by_day, top_referrers, top_countries.

## GET /health
Dependency check: `{"status": "healthy", "redis": "...", "database": "...", "kafka": "..."}`

## Rate Limiting
100 requests/60s per IP. Returns 429 with Retry-After header.
