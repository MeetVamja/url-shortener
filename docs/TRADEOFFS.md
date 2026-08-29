# Design Tradeoffs — Interview Preparation

## 1. Short Codes: Counter + Base62 vs Hash
**Chosen: Counter + Base62** — Zero collisions. Redis INCR is atomic O(1).
Hash truncation (MD5/SHA) causes collisions requiring retry logic.

## 2. Shard Routing: Consistent Hashing vs Modulo
**Chosen: Consistent Hashing** — Adding shard 4 to 3 shards moves ~25% of keys.
Modulo remaps 75% (catastrophic). 150 virtual nodes ensure even distribution.

## 3. Collision Detection: Bloom Filter vs DB Check
**Chosen: Bloom filter first pass** — O(1) ~1μs check. FPR < 0.01% at 1M entries.
Eliminates 99.99% of unnecessary DB round-trips on writes.

## 4. Rate Limiting: Sliding Window vs Fixed Window
**Chosen: Sliding Window (Redis sorted sets)** — Fixed window allows 2x burst at boundary.
Sliding window: ZADD timestamp, ZREMRANGEBYSCORE to trim, ZCARD to count.

## 5. Analytics: Async Kafka vs Sync DB Writes
**Chosen: Async Kafka** — Fire-and-forget. Zero latency impact on redirects.
Events are replayable. Consumer failures don't affect hot path.

## 6. Cache: Read-Through vs Write-Through
**Chosen: Read-Through** — URL shortener is read-heavy (100:1 ratio).
Popular URLs stay cached. Long-tail expires naturally. 94-97% hit rate.

## 7. C++ Hot Path vs Pure Python
**Chosen: C++ for Bloom + Hash Ring** — 10x faster on operations called every request.
HTTP/DB I/O dominates, so only hot-path computation benefits from C++.
