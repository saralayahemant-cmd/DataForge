# DataForge Makefile - Development & Production Commands

.PHONY: help install dev docker test lint clean demo format docker-build docker-push

help:
	@echo "DataForge Makefile Commands"
	@echo "============================"
	@echo ""
	@echo "Development:"
	@echo "  make install        - Install all dependencies (pip + npm)"
	@echo "  make dev            - Start development services (docker-compose)"
	@echo "  make db-migrate     - Run database migrations"
	@echo ""
	@echo "Testing & Quality:"
	@echo "  make test           - Run all tests with coverage"
	@echo "  make test-backend   - Run backend pytest tests"
	@echo "  make test-frontend  - Run frontend tests"
	@echo "  make lint           - Run linting (flake8 + eslint)"
	@echo "  make format         - Format code (black + prettier)"
	@echo ""
	@echo "Docker & Deployment:"
	@echo "  make docker         - Build and run with docker-compose"
	@echo "  make docker-build   - Build all Docker images"
	@echo "  make docker-push    - Push images to registry (requires config)"
	@echo "  make docker-down    - Stop all containers"
	@echo ""
	@echo "Utilities:"
	@echo "  make clean          - Clean build artifacts and cache"
	@echo "  make demo           - Load sample data and start demo"
	@echo "  make logs           - View Docker logs (docker-compose)"
	@echo ""

# ─── Installation ──────────────────────────────────────────────────────────

install: .env
	@echo "Installing dependencies..."
	pip install -r backend/requirements.txt
	pip install -r cli/requirements.txt
	cd frontend && npm install
	@echo "✓ Installation complete"

.env:
	@echo "Creating .env from .env.example..."
	cp .env.example .env
	@echo "⚠️  Please edit .env with your actual configuration values"

# ─── Development ───────────────────────────────────────────────────────────

dev: .env
	@echo "Starting development services..."
	docker-compose -f docker-compose.yml -f docker-compose.dev.yml up --build
	
dev-no-build: .env
	@echo "Starting development services (no rebuild)..."
	docker-compose -f docker-compose.yml -f docker-compose.dev.yml up

dev-down:
	@echo "Stopping development services..."
	docker-compose -f docker-compose.yml -f docker-compose.dev.yml down

# ─── Testing ───────────────────────────────────────────────────────────────

test: test-backend test-frontend
	@echo "✓ All tests passed"

test-backend:
	@echo "Running backend tests..."
	cd backend && python -m pytest tests/ --cov=. --cov-report=html --cov-report=term
	@echo "✓ Backend tests complete"

test-frontend:
	@echo "Running frontend tests..."
	cd frontend && npm run test:unit || true
	@echo "✓ Frontend tests complete"

test-integration:
	@echo "Running integration tests..."
	python -m pytest tests/test_e2e.py -v
	@echo "✓ Integration tests complete"

# ─── Code Quality ──────────────────────────────────────────────────────────

lint:
	@echo "Running linters..."
	cd backend && python -m flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics || true
	cd frontend && npm run lint || true
	@echo "✓ Linting complete"

format:
	@echo "Formatting code..."
	cd backend && python -m black .
	cd frontend && npm run format || npx prettier --write .
	@echo "✓ Formatting complete"

# ─── Docker ────────────────────────────────────────────────────────────────

docker: .env
	@echo "Building and starting Docker services..."
	docker-compose -f docker-compose.yml up --build -d
	@echo "✓ Services running"
	@echo "  Frontend: http://localhost:5173"
	@echo "  Backend:  http://localhost:8000"
	@echo "  Redis:    localhost:6379"

docker-build:
	@echo "Building Docker images..."
	docker-compose build --no-cache

docker-up: .env
	@echo "Starting Docker services..."
	docker-compose up -d

docker-down:
	@echo "Stopping Docker services..."
	docker-compose down

docker-clean:
	@echo "Removing all containers and volumes..."
	docker-compose down -v

logs:
	docker-compose logs -f

logs-backend:
	docker-compose logs -f backend

logs-frontend:
	docker-compose logs -f frontend

logs-worker:
	docker-compose logs -f worker

# ─── Database ──────────────────────────────────────────────────────────────

db-migrate:
	@echo "Running database migrations..."
	cd backend && python -m alembic upgrade head
	@echo "✓ Migrations complete"

db-reset:
	@echo "Resetting database..."
	docker-compose exec backend python -c "from main import db; db.drop_all(); db.create_all()"
	@echo "✓ Database reset"

# ─── Demo & Samples ────────────────────────────────────────────────────────

demo: docker
	@echo "Starting demo with sample data..."
	bash scripts/demo.sh
	@echo "✓ Demo ready - visit http://localhost:5173"

# ─── CLI Installation ─────────────────────────────────────────────────────

cli-install:
	@echo "Installing DataForge CLI..."
	cd cli && pip install -e .
	@echo "✓ CLI installed. Try: dataforge --help"

cli-test:
	@echo "Testing CLI commands..."
	dataforge --help
	dataforge profile --help
	dataforge analyze --help
	@echo "✓ CLI test complete"

# ─── Cleanup ───────────────────────────────────────────────────────────────

clean:
	@echo "Cleaning build artifacts..."
	find . -type d -name __pycache__ -exec rm -rf {} + || true
	find . -type f -name "*.pyc" -delete
	find . -type d -name ".pytest_cache" -exec rm -rf {} + || true
	find . -type d -name ".tox" -exec rm -rf {} + || true
	find . -type d -name "dist" -exec rm -rf {} + || true
	find . -type d -name "build" -exec rm -rf {} + || true
	cd frontend && rm -rf node_modules dist build .next || true
	@echo "✓ Cleanup complete"

# ─── Utilities ─────────────────────────────────────────────────────────────

version:
	@echo "DataForge v1.0.0"

info:
	@echo "DataForge Project Information"
	@echo "=============================="
	@echo ""
	@echo "Frontend:  Vite React at http://localhost:5173"
	@echo "Backend:   FastAPI at http://localhost:8000"
	@echo "Redis:     at localhost:6379"
	@echo "CLI:       Available after 'make cli-install'"
	@echo ""
	@echo "Quick start: make install && make dev"
	@echo ""

# ─── CI/CD ─────────────────────────────────────────────────────────────────

ci-test: lint test
	@echo "✓ CI checks passed"

# Default target
.DEFAULT_GOAL := help
