"""Async database session management with shard-aware connection pooling."""
import logging
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from src.api.config import settings

logger = logging.getLogger(__name__)
_engines: dict[str, any] = {}
_session_factories: dict[str, async_sessionmaker] = {}

async def init_all_shards():
    """Initialize async engine + session factory for each shard and create tables."""
    from src.api.models.url import Base
    for i, url in enumerate(settings.shard_urls):
        name = f"shard_{i + 1}"
        engine = create_async_engine(
            url, pool_size=settings.DB_POOL_SIZE,
            max_overflow=settings.DB_MAX_OVERFLOW,
            pool_pre_ping=True, echo=False,
        )
        _engines[name] = engine
        _session_factories[name] = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info(f"Shard {name} initialized")

async def close_all_shards():
    for engine in _engines.values():
        await engine.dispose()
    _engines.clear()
    _session_factories.clear()
    logger.info("All shard connections closed")

def get_session_factory(shard_name: str) -> async_sessionmaker:
    if shard_name not in _session_factories:
        raise ValueError(f"Unknown shard: {shard_name}")
    return _session_factories[shard_name]
