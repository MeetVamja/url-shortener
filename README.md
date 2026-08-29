# URL Shortener at Scale

A distributed URL shortener built with **Python (FastAPI) + C++ (pybind11)** featuring
database sharding, Redis caching, Kafka analytics, sliding window rate limiting, and
Bloom filter collision detection.

---

## 1. Prerequisites

**macOS**

```bash
brew install python@3.11 git cmake
brew install --cask docker   # then open Docker Desktop and wait until it is "running"
```

**Ubuntu/Linux**

```bash
sudo apt update
sudo apt install python3.11 python3.11-venv python3-pip git cmake g++ curl
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker $USER   # log out/in afterwards
```

Verify: `python3 --version` (3.11+), `docker --version`, `docker compose version`.

---

## 2. Setup

```bash
# 1. Environment config
cp .env.example .env

# 2. Python virtual environment
python3 -m venv venv
source venv/bin/activate            # Windows: venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt

# 3. (Optional) Build C++ modules — the project falls back to Python without this
cd src/cpp && mkdir -p build && cd build
cmake ..            # if pybind11 not found: cmake .. -Dpybind11_DIR=$(python3 -m pybind11 --cmakedir)
make
cd ../../..
```

---

## 3. Running

```bash
# Start infrastructure (Postgres shards 5432-5434, Redis, Kafka, Zookeeper, Prometheus, Grafana)
docker compose up -d
docker compose ps          # all containers should be "Up"

# Start the API server
uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload
```

- API: http://localhost:8000
- Interactive docs (Swagger): http://localhost:8000/docs

"Kafka not available: ... Analytics disabled." is safe to ignore — the API runs without Kafka.

---

## 4. Basic Usage

```bash
# Create a short URL
curl -s -X POST http://localhost:8000/api/v1/shorten \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.google.com"}'

# Create with custom alias + expiry
curl -s -X POST http://localhost:8000/api/v1/shorten \
  -H "Content-Type: application/json" \
  -d '{"url": "https://github.com", "custom_alias": "gh", "expires_in_hours": 48}'

# Redirect (301 + Location header)
curl -I http://localhost:8000/aaaaaab

# Analytics for a code
curl -s http://localhost:8000/api/v1/analytics/aaaaaab

# Health check (Redis / Postgres / Kafka status + shard distribution)
curl -s http://localhost:8000/health
```

---

## 5. Testing

```bash
source venv/bin/activate

pytest tests/unit/ -v                                   # unit tests, no Docker needed
pytest tests/unit/ -v --cov=src --cov-report=term-missing
cd src/cpp/build && ctest --verbose && cd ../../..      # C++ tests (if built)

# Load test (API server must be running)
locust -f tests/load/locustfile.py --host=http://localhost:8000
# UI at http://localhost:8089  — or headless:
locust -f tests/load/locustfile.py --host=http://localhost:8000 \
  --users 50 --spawn-rate 10 --run-time 30s --headless
```

---

## 6. Monitoring

- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000 (admin / admin) — add Prometheus data source `http://prometheus:9090`
- Raw metrics: `curl -s http://localhost:8000/metrics`

---

## 7. Make Commands

```bash
make help           # list all commands
make run            # start API server
make test-unit      # run unit tests
make test-load      # start Locust load tests
make build-cpp      # build C++ modules
make infra-up       # start Docker services
make infra-down     # stop Docker services
make clean          # remove build artifacts
```

---

## 8. Troubleshooting

| Symptom | Fix |
| --- | --- |
| Containers not starting | `docker compose ps`, then `docker compose logs <service>` |
| Redis keeps restarting | `redis.conf` has inline comments — remove them, `docker compose restart redis` |
| Port already in use | `lsof -i :<port>` then `kill -9 <PID>`, or change ports in `docker-compose.yml` |
| `ModuleNotFoundError` | `source venv/bin/activate && pip install -r requirements.txt` |
| Kafka / C++ warnings | Safe to ignore — API works with fallbacks |
| Connection refused | `docker compose down && docker compose up -d`, wait ~10s, restart API |

---

## Documentation

- `docs/ARCHITECTURE.md` — system design deep-dive
- `docs/API.md` — endpoint reference
- `docs/TRADEOFFS.md` — key design decisions
- `docs/BENCHMARKS.md` — load test results
