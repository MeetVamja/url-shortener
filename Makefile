.PHONY: help setup run test clean

help:
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

setup: ## First-time project setup
	cp -n .env.example .env || true
	python3 -m venv venv
	. venv/bin/activate && pip install -r requirements.txt
	cd src/cpp && mkdir -p build && cd build && cmake .. && make

build-cpp: ## Build C++ modules
	cd src/cpp && mkdir -p build && cd build && cmake .. && make

infra-up: ## Start all Docker services
	docker compose up -d

infra-down: ## Stop all Docker services
	docker compose down

run: ## Run single API instance (development)
	uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload

run-multi: ## Run 3 API instances behind Nginx
	docker compose up -d --build

test: test-unit test-integration ## Run all tests

test-unit: ## Run unit tests
	pytest tests/unit -v --cov=src --cov-report=term-missing

test-integration: ## Run integration tests (Docker required)
	pytest tests/integration -v

test-cpp: ## Run C++ unit tests
	cd src/cpp/build && ctest --verbose

test-load: ## Run Locust load tests (open http://localhost:8089)
	locust -f tests/load/locustfile.py --host=http://localhost:8000

migrate: ## Initialize database tables
	python3 -c "import asyncio; from src.api.db.session import init_all_shards; asyncio.run(init_all_shards())"

kafka-topics: ## Create Kafka topics
	bash infra/kafka/topics.sh

clean: ## Clean build artifacts
	rm -rf src/cpp/build __pycache__ .pytest_cache .coverage
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true

lint: ## Run linters
	ruff check src/ tests/

format: ## Format code
	ruff format src/ tests/
