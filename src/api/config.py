"""Application configuration via pydantic-settings."""
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    APP_NAME: str = "url-shortener"
    BASE_URL: str = "http://localhost:8000"
    DEBUG: bool = True

    # PostgreSQL Shards
    DB_SHARD_1_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/urlshortener_shard1"
    DB_SHARD_2_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5433/urlshortener_shard2"
    DB_SHARD_3_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5434/urlshortener_shard3"
    NUM_SHARDS: int = 3
    DB_POOL_SIZE: int = 20
    DB_MAX_OVERFLOW: int = 10

    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_CACHE_TTL: int = 3600
    REDIS_MAX_CONNECTIONS: int = 50

    KAFKA_BOOTSTRAP_SERVERS: str = "localhost:9092"
    KAFKA_CLICKS_TOPIC: str = "url.clicks"
    KAFKA_CREATED_TOPIC: str = "url.created"
    KAFKA_EXPIRED_TOPIC: str = "url.expired"

    RATE_LIMIT_REQUESTS: int = 100
    RATE_LIMIT_WINDOW_SECONDS: int = 60

    BLOOM_FILTER_SIZE: int = 10_000_000
    BLOOM_FILTER_HASH_COUNT: int = 7
    SHORT_CODE_LENGTH: int = 7

    @property
    def shard_urls(self) -> list[str]:
        return [self.DB_SHARD_1_URL, self.DB_SHARD_2_URL, self.DB_SHARD_3_URL]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()
