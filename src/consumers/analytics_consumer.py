"""Analytics consumer — aggregates click data from Kafka."""
import logging
from collections import defaultdict
from src.consumers.base_consumer import BaseConsumer

logger = logging.getLogger(__name__)

class AnalyticsConsumer(BaseConsumer):
    def __init__(self, bootstrap_servers: str):
        super().__init__("url.clicks", bootstrap_servers, "analytics-group")
        self.clicks = defaultdict(int)
        self.unique_ips = defaultdict(set)
        self.referrers = defaultdict(lambda: defaultdict(int))
        self.daily = defaultdict(lambda: defaultdict(int))

    async def process(self, event: dict):
        sc = event["short_code"]
        self.clicks[sc] += 1
        self.unique_ips[sc].add(event.get("ip_address", "unknown"))
        self.referrers[sc][event.get("referrer", "direct") or "direct"] += 1
        self.daily[sc][event.get("timestamp", "")[:10]] += 1
        logger.debug(f"Click: {sc} total={self.clicks[sc]}")

if __name__ == "__main__":
    import asyncio
    asyncio.run(AnalyticsConsumer("localhost:9092").run())
