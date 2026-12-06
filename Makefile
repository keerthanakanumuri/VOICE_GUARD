.PHONY: run test bench build stop

# One-command startup — builds and starts backend + frontend
run:
	docker-compose up --build

# Run backend only (no Docker)
dev:
	uvicorn src.main:app --reload --port 8000

# Run automated test suite
test:
	python -m pytest tests/ -v

# Run Locust headless benchmark (backend must be running on :8000)
bench:
	locust -f benchmarks/locustfile.py --host=http://localhost:8000 \
		--headless -u 50 -r 10 --run-time 60s --csv=benchmarks/results

# Build Docker images only
build:
	docker-compose build

# Stop all running containers
stop:
	docker-compose down
