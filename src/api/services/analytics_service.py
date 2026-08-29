"""Kafka analytics producer — fire-and-forget click events."""
import json, logging
from datetime import datetime, timezone
from typing import Optional
from src.api.config import settings

logger = logging.getLogger(__name__)

class AnalyticsService:
    def __init__(self):
        self.producer = None

    async def start(self):
        try:
            from aiokafka import AIOKafkaProducer
            self.producer = AIOKafkaProducer(
                bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
                value_serializer=lambda v: json.dumps(v).encode("utf-8"),
                key_serializer=lambda k: k.encode("utf-8") if k else None,
            )
            await self.producer.start()
            logger.info("Kafka producer started")
        except Exception as e:
            logger.warning(f"Kafka not available: {e}. Analytics disabled.")
            self.producer = None

    async def stop(self):
        if self.producer:
            await self.producer.stop()

    async def track_click(self, short_code: str, ip: Optional[str] = None,
                          user_agent: Optional[str] = None, referrer: Optional[str] = None):
        if not self.producer: return
        try:
            await self.producer.send(settings.KAFKA_CLICKS_TOPIC, key=short_code,
                value={"short_code": short_code, "ip_address": ip, "user_agent": user_agent,
                       "referrer": referrer, "timestamp": datetime.now(timezone.utc).isoformat()})
        except Exception as e:
            logger.error(f"Click event failed: {e}")

    async def track_creation(self, short_code: str, original_url: str):
        if not self.producer: return
        try:
            await self.producer.send(settings.KAFKA_CREATED_TOPIC, key=short_code,
                value={"short_code": short_code, "original_url": original_url,
                       "timestamp": datetime.now(timezone.utc).isoformat()})
        except Exception as e:
            logger.error(f"Creation event failed: {e}")

    async def is_healthy(self) -> bool:
        return self.producer is not None
