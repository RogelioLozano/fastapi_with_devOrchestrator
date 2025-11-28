.PHONY: help install run run-prod dev dev-postgres dev-sqlite dev-no-db db-up db-down test lint format clean

# Dynamically get the number of CPU cores
WORKERS := $(shell sysctl -n hw.ncpu 2>/dev/null || nproc 2>/dev/null || echo 4)

help:
	@echo "Available commands:"
	@echo ""
	@echo "Installation & Setup:"
	@echo "  make install           - Install dependencies"
	@echo ""
	@echo "Development:"
	@echo "  make dev               - Full dev environment (FastAPI + postgres + tests watcher)"
	@echo "  make dev-sqlite        - Dev environment with SQLite (no Docker needed)"
	@echo "  make dev-no-db         - Dev environment without database startup"
	@echo ""
	@echo "Database Management:"
	@echo "  make db-up             - Start PostgreSQL container"
	@echo "  make db-down           - Stop PostgreSQL container"
	@echo ""
	@echo "Individual Services:"
	@echo "  make run               - Run FastAPI server only (with auto-reload)"
	@echo "  make run-prod          - Run production server ($(WORKERS) workers)"
	@echo "  make test              - Run tests once"
	@echo "  make test-watch        - Run tests in watch mode"
	@echo ""
	@echo "Code Quality:"
	@echo "  make lint              - Run linters (ruff, mypy)"
	@echo "  make format            - Format code (black, isort)"
	@echo "  make clean             - Clean up cache files"

install:
	pip install -r requirements.txt

# ============= Development Targets =============

dev: db-up
	python devServer.py

dev-sqlite:
	python devServer.py --sqlite

dev-no-db:
	python devServer.py --no-db

# ============= Database Targets =============

db-up:
	@echo "Starting PostgreSQL container..."
	docker-compose up -d
	@echo "PostgreSQL started. Waiting for readiness..."
	@sleep 3
	@echo "PostgreSQL is ready! Connect with: postgresql://postgres:postgres@localhost:5432/technical_challenge"

db-down:
	@echo "Stopping PostgreSQL container..."
	docker-compose down

# ============= Server Targets =============

run:
	uvicorn app.main:create_app --factory --reload --host 127.0.0.1 --port 8000

run-prod:
	uvicorn app.main:create_app --factory --host 0.0.0.0 --port 8000 --workers $(WORKERS)

# ============= Testing Targets =============

test:
	pytest -v

test-watch:
	ptw --runner pytest -v

# ============= Code Quality Targets =============

lint:
	ruff check .
	mypy app/

format:
	black .
	isort .

# ============= Cleanup Targets =============

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name '*.pyc' -delete
	find . -type d -name '.pytest_cache' -exec rm -rf {} +
	find . -type d -name '.mypy_cache' -exec rm -rf {} +
	find . -type d -name '.ruff_cache' -exec rm -rf {} +
	rm -f assets/dev_db.sqlite
	@echo "Cache files cleaned"
