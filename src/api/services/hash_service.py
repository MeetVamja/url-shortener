"""Hash service: C++ Bloom filter + Consistent Hash Ring via pybind11.
Falls back to Python implementations if C++ modules aren't compiled."""
import logging, sys, os

logger = logging.getLogger(__name__)

_cpp_build_dir = os.path.join(os.path.dirname(__file__), "../../cpp/build")
if os.path.exists(_cpp_build_dir):
    sys.path.insert(0, os.path.abspath(_cpp_build_dir))

try:
    from url_shortener_cpp import BloomFilter, HashRing
    CPP_AVAILABLE = True
    logger.info("C++ modules loaded (pybind11)")
except ImportError:
    CPP_AVAILABLE = False
    logger.warning("C++ modules not available, using Python fallbacks")

# ── Python Fallbacks ─────────────────────────────────
class _PyBloomFilter:
    def __init__(self, size: int, num_hashes: int):
        self.size, self.num_hashes, self._count = size, num_hashes, 0
        self.bits = bytearray(size // 8 + 1)

    def _hashes(self, item: str) -> list[int]:
        import hashlib
        return [int(hashlib.md5(f"{item}:{i}".encode()).hexdigest(), 16) % self.size for i in range(self.num_hashes)]

    def add(self, item: str):
        for p in self._hashes(item):
            self.bits[p // 8] |= 1 << (p % 8)
        self._count += 1

    def possibly_contains(self, item: str) -> bool:
        return all(self.bits[p // 8] & (1 << (p % 8)) for p in self._hashes(item))

    def false_positive_rate(self) -> float:
        import math
        if self._count == 0: return 0.0
        return (1 - math.exp(-self.num_hashes * self._count / self.size)) ** self.num_hashes

    def clear(self):
        self.bits = bytearray(self.size // 8 + 1)
        self._count = 0

class _PyHashRing:
    def __init__(self, virtual_nodes: int = 150):
        import bisect
        self.vn = virtual_nodes
        self.ring: dict[int, str] = {}
        self.keys: list[int] = []

    def _hash(self, key: str) -> int:
        import hashlib
        return int(hashlib.md5(key.encode()).hexdigest(), 16) % (2**32)

    def add_node(self, node: str):
        import bisect
        for i in range(self.vn):
            h = self._hash(f"{node}:vn{i}")
            self.ring[h] = node
            bisect.insort(self.keys, h)

    def remove_node(self, node: str):
        remove = [k for k, v in self.ring.items() if v == node]
        for k in remove:
            del self.ring[k]
            self.keys.remove(k)

    def get_node(self, key: str) -> str:
        import bisect
        if not self.ring: raise ValueError("Hash ring is empty")
        h = self._hash(key)
        idx = bisect.bisect_right(self.keys, h)
        if idx >= len(self.keys): idx = 0
        return self.ring[self.keys[idx]]

    def get_distribution(self) -> dict[str, float]:
        total = len(self.keys)
        if total == 0: return {}
        counts: dict[str, int] = {}
        for n in self.ring.values():
            counts[n] = counts.get(n, 0) + 1
        return {n: c / total for n, c in counts.items()}

# ── Unified Service ──────────────────────────────────
class HashService:
    def __init__(self, bloom_size: int, bloom_hashes: int, shard_nodes: list[str]):
        if CPP_AVAILABLE:
            self.bloom = BloomFilter(bloom_size, bloom_hashes)
            self.ring = HashRing(150)
        else:
            self.bloom = _PyBloomFilter(bloom_size, bloom_hashes)
            self.ring = _PyHashRing(150)

        for node in shard_nodes:
            self.ring.add_node(node)

        dist = self.ring.get_distribution()
        for node, pct in dist.items():
            logger.info(f"  {node}: {pct:.1%} of key space")

    def check_collision(self, short_code: str) -> bool:
        return self.bloom.possibly_contains(short_code)

    def register_code(self, short_code: str):
        self.bloom.add(short_code)

    def get_shard(self, short_code: str) -> str:
        return self.ring.get_node(short_code)

    def get_bloom_fpr(self) -> float:
        return self.bloom.false_positive_rate()

    def get_shard_distribution(self) -> dict[str, float]:
        return self.ring.get_distribution()
