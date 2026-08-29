# Architecture

## Request Flows

### Create (POST /api/v1/shorten)
1. Rate limit check (Redis sorted set)
2. Generate code (Redis INCR + Base62) or validate alias
3. Bloom filter collision check (C++)
4. Route to shard (C++ hash ring)
5. Insert into PostgreSQL shard
6. Cache in Redis
7. Fire Kafka event (async)

### Redirect (GET /{code}) — Hot Path
1. Rate limit check
2. Redis cache → HIT: skip to step 5
3. MISS: Route to shard → query DB → check expiry
4. Populate cache
5. Fire Kafka click event (non-blocking)
6. 301 redirect

## Layers
- **Nginx**: Round-robin LB, health checks, secondary rate limiting
- **FastAPI**: Async API with Pydantic validation, Prometheus metrics
- **C++ (pybind11)**: Bloom filter (MurmurHash3) + Consistent hash ring (FNV-1a)
- **Redis**: Read-through cache, sliding window rate limiter, atomic counter
- **PostgreSQL Shards**: Identical schema, routed via consistent hashing
- **Kafka**: Decoupled analytics pipeline (clicks, geo, referrers)
- **Prometheus + Grafana**: Throughput, latency, cache hit rate, shard load
