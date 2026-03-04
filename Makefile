.PHONY: help dev build test lint format migrate seed down restart dev-logs

help:
	@echo "Available commands:"
	@echo "  make dev          - Start development environment"
	@echo "  make down         - Stop all containers"
	@echo "  make restart      - Restart backend container"
	@echo "  make dev-logs     - View backend logs"
	@echo "  make test         - Run tests"
	@echo "  make test-cov     - Run tests with coverage report"
	@echo "  make lint         - Run linters"
	@echo "  make format       - Format code"
	@echo "  make migrate      - Run database migrations"
	@echo "  make seed         - Seed database with sample data"
	@echo "  make db-shell     - Open postgres shell"
	@echo "  make health       - Check API health"
	@echo "  make docs         - Open API documentation"

# Development
dev:
	docker compose up -d

dev-logs:
	docker compose logs -f backend

down:
	docker compose down

restart:
	docker compose restart backend

# Database
migrate:
	docker compose exec backend alembic upgrade head

migrate-create:
	docker compose exec backend alembic revision --autogenerate -m "$(name)"

migrate-down:
	docker compose exec backend alembic downgrade -1

seed:
	docker compose exec backend python seed.py

db-shell:
	docker compose exec postgres psql -U admin workflow_db

# Testing
test:
	docker compose exec backend pytest -v

test-cov:
	docker compose exec backend pytest --cov=app --cov-report=html

test-watch:
	docker compose exec backend ptw -- -v

# Code quality
lint:
	cd apps/backend && ruff check . && mypy app/ || true
	cd apps/frontend && npm run lint || true

format:
	cd apps/backend && black . && ruff check --fix .
	cd apps/frontend && npm run format || true

# Build
build:
	docker compose build

build-prod:
	docker compose -f docker-compose.production.yml build

# Health
health:
	curl -s http://localhost:3001/api/health | python3 -m json.tool

# Docs
docs:
	@echo "Opening API docs at http://localhost:3001/api/docs"

# Git
setup-git-hooks:
	@echo "Setting up git hooks..."
	@mkdir -p .git/hooks
	@echo '#!/bin/bash\nmake lint' > .git/hooks/pre-commit
	@chmod +x .git/hooks/pre-commit
