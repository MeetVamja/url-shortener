"""Database shard router using consistent hashing (C++ hash ring)."""
import logging
from src.api.db.session import get_session_factory

logger = logging.getLogger(__name__)

class ShardRouter:
    """Routes queries to correct shard via C++ consistent hash ring."""
    def __init__(self, hash_ring, shard_names: list[str]):
        self.hash_ring = hash_ring
        self.shard_names = shard_names

    def get_shard(self, key: str) -> str:
        return self.hash_ring.get_node(key)

    async def get_session(self, key: str):
        shard = self.get_shard(key)
        factory = get_session_factory(shard)
        return factory()

    def get_distribution(self) -> dict[str, float]:
        return self.hash_ring.get_distribution()
