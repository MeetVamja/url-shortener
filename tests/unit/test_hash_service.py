"""Test Python fallback Bloom filter and Hash ring."""
import pytest
from src.api.services.hash_service import _PyBloomFilter, _PyHashRing

class TestPyBloomFilter:
    def test_no_false_negatives(self):
        bf = _PyBloomFilter(100000, 7)
        items = [f"code_{i}" for i in range(1000)]
        for item in items: bf.add(item)
        for item in items: assert bf.possibly_contains(item)

    def test_clear(self):
        bf = _PyBloomFilter(10000, 7)
        bf.add("test"); bf.clear()
        assert not bf.possibly_contains("test")

    def test_fpr_reasonable(self):
        bf = _PyBloomFilter(1000000, 7)
        for i in range(10000): bf.add(f"k_{i}")
        fp = sum(1 for i in range(50000) if bf.possibly_contains(f"no_{i}"))
        assert fp / 50000 < 0.02

class TestPyHashRing:
    def test_consistent(self):
        ring = _PyHashRing(150)
        for s in ["s1", "s2", "s3"]: ring.add_node(s)
        assert ring.get_node("key") == ring.get_node("key")

    def test_distribution(self):
        ring = _PyHashRing(150)
        for s in ["s1", "s2", "s3"]: ring.add_node(s)
        counts = {"s1": 0, "s2": 0, "s3": 0}
        for i in range(10000): counts[ring.get_node(f"k_{i}")] += 1
        for c in counts.values(): assert 0.20 < c / 10000 < 0.45

    def test_remove_node(self):
        ring = _PyHashRing(150)
        for s in ["s1", "s2", "s3"]: ring.add_node(s)
        ring.remove_node("s2")
        for i in range(100): assert ring.get_node(f"k_{i}") in ["s1", "s3"]

    def test_empty_raises(self):
        ring = _PyHashRing(150)
        with pytest.raises(ValueError): ring.get_node("key")
