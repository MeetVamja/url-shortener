# Benchmark Results

## How to Run
```bash
docker compose up -d
uvicorn src.api.main:app --port 8000
locust -f tests/load/locustfile.py --host=http://localhost:8000
# Open http://localhost:8089, set users and spawn rate
```

## Results (measured 2026-08-28, single MacBook Air, all services in Docker + local API, C++ modules built)
200 concurrent users, spawn rate 50/s, 60s run, 10:1:1 redirect:create:analytics ratio (`tests/load/locustfile.py`)

| Metric | Value |
|--------|-------|
| Total requests | 34,139 |
| Failures | 0 (0.00%) |
| Overall throughput | 578 req/s |
| Redirect (`GET /{code}`) throughput | ~468 req/s |
| Redirect P50 latency | 24 ms |
| Redirect P95 latency | 110 ms |
| Redirect P99 latency | 310 ms |
| Redis cache hit rate | 99.999% (77,248 hits / 1 miss) |

Notes: rate limiter (100 req/60s per IP) was temporarily raised for this run since Locust originates from a single IP — otherwise the sliding-window limiter (a deliberate feature, see TRADEOFFS.md #4) throttles single-source load tests, not real per-client throughput. Cache hit rate is near-100% because the whole working set (10K codes max) stays within the 1-hour Redis TTL during a 60s test — expect lower in a longer-running, colder-cache production scenario.

## C++ vs Python Fallback (A/B, measured 2026-08-28)

Same codebase has two implementations of the hot-path Bloom filter + hash ring
(`src/api/services/hash_service.py`): a pybind11 C++ extension and a pure-Python
fallback. Benchmarked both in isolation and via identical Locust runs against
the live API (200 users, 60s, same request mix) to isolate the C++ contribution.

**Isolated function-level microbenchmark** (200K calls each):
| Operation | Python | C++ | Speedup |
|---|---|---|---|
| Bloom filter `add()` | 182K ops/sec | 4.53M ops/sec | 24.9x (96.0% faster) |
| Bloom filter `possibly_contains()` | 185K ops/sec | 5.23M ops/sec | 28.3x (96.5% faster) |
| Hash ring `get_node()` | 1.07M ops/sec | 5.33M ops/sec | 5.0x (80.0% faster) |
| Combined per-request hot path | 6.34 µs | 0.38 µs | 16.8x (94.0% latency reduction) |

**End-to-end API impact** (full HTTP request through FastAPI + Redis + Postgres,
identical Locust load in both runs):
| Metric | Python fallback | C++ (pybind11) | Improvement |
|---|---|---|---|
| Redirect P50 latency | 33 ms | 24 ms | 27.3% lower |
| Redirect P95 latency | 180 ms | 110 ms | 38.9% lower |
| Redirect P99 latency | 520 ms | 310 ms | 40.4% lower |
| Overall throughput | 552 req/s | 578 req/s | +4.9% |

The microbenchmark speedup (~17-28x) is far larger than the end-to-end gain
because network/DB/Redis I/O dominates total request time — consistent with
TRADEOFFS.md #7. The tail-latency improvement (P95/P99 dropping 39-40%) is the
most representative real-world number: CPU-bound hot-path work becomes visible
precisely under concurrent load, which is when it matters most.

## Consistent Hashing vs Modulo Sharding (measured 2026-08-28)

Simulated scaling from 3 shards to 4 using the actual `HashRing` (C++) vs plain
`hash(key) % N`, 100,000 keys (`src/api/services/hash_service.py`, TRADEOFFS.md #2).

| Strategy | Keys remapped on scale-out (3→4 shards) |
|---|---|
| Modulo (`hash % N`) | 74,794 / 100,000 (74.79%) |
| Consistent hashing (150 virtual nodes) | 38,642 / 100,000 (38.64%) |

**48.3% fewer keys need to move** (1.94x less data movement / cache invalidation)
when adding a shard with consistent hashing vs modulo. (Note: real remap rate is
higher than the theoretical ~25% minimum — virtual-node placement isn't perfectly
uniform at this node count. Still a clear, measured win over modulo's ~75%.)

## Bloom Filter vs Always-Query-DB for Alias Collisions (measured 2026-08-28)

Replicates `url_service.create_short_url()`'s exact collision-check path: 2,000
brand-new (non-colliding) custom aliases, checked against the real Postgres shard
container over the same query `_check_db_exists()` runs (TRADEOFFS.md #3).

| Approach | Total time (2,000 checks) | Per-check |
|---|---|---|
| Always query DB | 925.08 ms | 0.463 ms |
| Bloom filter first (C++) | 0.46 ms | 0.00023 ms |

**100% of DB round-trips avoided** for non-colliding aliases (0/2,000 triggered a
fallback DB check) — **2,005x faster** collision check, ~0.46ms saved per URL
creation. Absolute savings are small per-request here because local Docker
Postgres is already sub-millisecond; the win compounds under real write load
where DB connections are the scarcer resource.

## Cache Hit vs Cache Miss — Read-Through Cache (measured 2026-08-28)

`GET /{code}` timed against the live API for guaranteed-cold (first request,
must query Postgres) vs guaranteed-warm (second request, Redis only) codes,
300 codes each (TRADEOFFS.md #6).

**Sequential (1 request at a time) — cache showed no benefit:**
| | Mean | P50 | P95 |
|---|---|---|---|
| Miss (cold) | 3.43ms | 3.35ms | 4.01ms |
| Hit (warm) | 3.75ms | 3.55ms | 4.60ms |

At N=1 concurrency, local Docker Postgres is already sub-millisecond, so Redis's
own round-trip overhead outweighs any DB time saved — the cache looked *slower*.
Reported honestly rather than discarded: a cache's value doesn't show up in
single-request latency on an idle local DB.

**50-way concurrent — where the cache pays off (DB connection pool contention):**
| | Mean | P50 | P95 | P99 |
|---|---|---|---|---|
| Miss (cold) | 124.02ms | 104.13ms | 398.14ms | 432.97ms |
| Hit (warm) | 91.36ms | 91.82ms | 145.06ms | 154.69ms |

**P95 latency 63.6% lower, mean 26.3% lower** under concurrent load — this is the
real, representative number. The cache's benefit is about protecting the DB
connection pool (`DB_POOL_SIZE=20`) under concurrent access, not raw per-request
speed on an empty local table.
