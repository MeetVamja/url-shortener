"""Core URL shortening business logic with Base62 encoding and shard routing."""
import logging, string
from datetime import datetime, timedelta, timezone
from typing import Optional
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from src.api.config import settings
from src.api.models.url import URL
from src.api.services.cache_service import CacheService
from src.api.services.hash_service import HashService
from src.api.db.session import get_session_factory

logger = logging.getLogger(__name__)
BASE62_CHARS = string.ascii_lowercase + string.ascii_uppercase + string.digits

def encode_base62(num: int) -> str:
    if num < 0: raise ValueError("Cannot encode negative numbers")
    if num == 0: return BASE62_CHARS[0]
    result = []
    base = len(BASE62_CHARS)
    while num > 0:
        result.append(BASE62_CHARS[num % base])
        num //= base
    return "".join(reversed(result))

def decode_base62(code: str) -> int:
    base = len(BASE62_CHARS)
    num = 0
    for char in code:
        idx = BASE62_CHARS.find(char)
        if idx == -1: raise ValueError(f"Invalid Base62 character: '{char}'")
        num = num * base + idx
    return num

class URLService:
    def __init__(self, cache: CacheService, hash_service: HashService):
        self.cache = cache
        self.hash_service = hash_service

    async def create_short_url(self, original_url: str, custom_alias: Optional[str] = None,
                                expires_in_hours: Optional[int] = None, creator_ip: Optional[str] = None) -> dict:
        if custom_alias:
            short_code = custom_alias
            if self.hash_service.check_collision(short_code):
                exists = await self._check_db_exists(short_code)
                if exists:
                    raise ValueError(f"Alias '{short_code}' is already taken")
        else:
            short_code = await self._generate_short_code()

        self.hash_service.register_code(short_code)
        expires_at = datetime.now(timezone.utc) + timedelta(hours=expires_in_hours) if expires_in_hours else None

        shard = self.hash_service.get_shard(short_code)
        factory = get_session_factory(shard)
        async with factory() as session:
            url_record = URL(short_code=short_code, original_url=original_url,
                           custom_alias=custom_alias, expires_at=expires_at, creator_ip=creator_ip)
            session.add(url_record)
            await session.commit()
            await session.refresh(url_record)

        cache_ttl = expires_in_hours * 3600 if expires_in_hours else None
        await self.cache.set_url(short_code, original_url, ttl=cache_ttl)
        logger.info(f"Created: {short_code} -> {original_url} (shard: {shard})")
        return {"short_code": short_code, "original_url": original_url,
                "expires_at": expires_at, "created_at": url_record.created_at}

    async def resolve_url(self, short_code: str) -> Optional[str]:
        cached = await self.cache.get_url(short_code)
        if cached:
            await self._increment_clicks(short_code)
            return cached

        shard = self.hash_service.get_shard(short_code)
        factory = get_session_factory(shard)
        async with factory() as session:
            result = await session.execute(select(URL).where(URL.short_code == short_code))
            url_record = result.scalar_one_or_none()
            if url_record is None: return None
            if url_record.is_expired():
                await self.cache.delete_url(short_code)
                return None
            await self.cache.set_url(short_code, url_record.original_url)
            await self._increment_clicks(short_code)
            return url_record.original_url

    async def get_analytics(self, short_code: str) -> Optional[dict]:
        shard = self.hash_service.get_shard(short_code)
        factory = get_session_factory(shard)
        async with factory() as session:
            result = await session.execute(select(URL).where(URL.short_code == short_code))
            url_record = result.scalar_one_or_none()
            if url_record is None: return None
            return {"short_code": short_code, "original_url": url_record.original_url,
                    "total_clicks": url_record.click_count, "unique_visitors": 0,
                    "created_at": url_record.created_at, "expires_at": url_record.expires_at,
                    "clicks_by_day": [], "top_referrers": [], "top_countries": []}

    async def delete_url(self, short_code: str) -> bool:
        shard = self.hash_service.get_shard(short_code)
        factory = get_session_factory(shard)
        async with factory() as session:
            result = await session.execute(select(URL).where(URL.short_code == short_code))
            url_record = result.scalar_one_or_none()
            if url_record is None: return False
            await session.delete(url_record)
            await session.commit()
        await self.cache.delete_url(short_code)
        return True

    async def _generate_short_code(self) -> str:
        counter = await self.cache.increment_counter()
        code = encode_base62(counter)
        min_len = settings.SHORT_CODE_LENGTH
        if len(code) < min_len:
            code = BASE62_CHARS[0] * (min_len - len(code)) + code
        return code

    async def _check_db_exists(self, short_code: str) -> bool:
        shard = self.hash_service.get_shard(short_code)
        factory = get_session_factory(shard)
        async with factory() as session:
            result = await session.execute(select(URL.id).where(URL.short_code == short_code))
            return result.scalar_one_or_none() is not None

    async def _increment_clicks(self, short_code: str):
        try:
            shard = self.hash_service.get_shard(short_code)
            factory = get_session_factory(shard)
            async with factory() as session:
                await session.execute(update(URL).where(URL.short_code == short_code).values(click_count=URL.click_count + 1))
                await session.commit()
        except Exception as e:
            logger.error(f"Click increment failed for {short_code}: {e}")
