"""Prometheus metrics definitions."""
from prometheus_client import Counter, Histogram, Gauge

REQUESTS_TOTAL = Counter("url_shortener_requests_total", "Total requests", ["method", "endpoint", "status"])
REQUEST_DURATION = Histogram("url_shortener_request_duration_seconds", "Request duration", ["method", "endpoint"],
    buckets=[0.001, 0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0])
CACHE_HITS = Counter("url_shortener_cache_hits_total", "Cache hits")
CACHE_MISSES = Counter("url_shortener_cache_misses_total", "Cache misses")
BLOOM_FPR = Gauge("url_shortener_bloom_fpr", "Bloom filter FPR")
RATE_LIMIT_EXCEEDED = Counter("url_shortener_rate_limit_exceeded_total", "Rate limit exceeded", ["ip"])
URLS_CREATED = Counter("url_shortener_urls_created_total", "URLs created")
URLS_REDIRECTED = Counter("url_shortener_redirects_total", "Redirects served")
SHARD_REQUESTS = Counter("url_shortener_shard_requests_total", "Requests per shard", ["shard"])
