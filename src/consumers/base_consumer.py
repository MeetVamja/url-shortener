"""Base Kafka consumer."""
import json, logging
from abc import ABC, abstractmethod
from aiokafka import AIOKafkaConsumer

logger = logging.getLogger(__name__)

class BaseConsumer(ABC):
    def __init__(self, topic: str, bootstrap_servers: str, group_id: str):
        self.topic, self.bootstrap_servers, self.group_id = topic, bootstrap_servers, group_id
        self.consumer = None

    async def start(self):
        self.consumer = AIOKafkaConsumer(self.topic, bootstrap_servers=self.bootstrap_servers,
            group_id=self.group_id, value_deserializer=lambda m: json.loads(m.decode("utf-8")),
            auto_offset_reset="earliest", enable_auto_commit=True)
        await self.consumer.start()

    async def stop(self):
        if self.consumer: await self.consumer.stop()

    async def run(self):
        await self.start()
        try:
            async for msg in self.consumer:
                try: await self.process(msg.value)
                except Exception as e: logger.error(f"Error processing: {e}")
        finally:
            await self.stop()

    @abstractmethod
    async def process(self, event: dict): pass
