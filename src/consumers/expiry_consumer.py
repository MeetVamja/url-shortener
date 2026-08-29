"""Expiry consumer — TTL-based URL cleanup."""
import logging
from src.consumers.base_consumer import BaseConsumer

logger = logging.getLogger(__name__)

class ExpiryConsumer(BaseConsumer):
    def __init__(self, bootstrap_servers: str):
        super().__init__("url.expired", bootstrap_servers, "expiry-group")

    async def process(self, event: dict):
        logger.info(f"Expiring: {event['short_code']}")

if __name__ == "__main__":
    import asyncio
    asyncio.run(ExpiryConsumer("localhost:9092").run())
