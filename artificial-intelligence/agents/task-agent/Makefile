.PHONY: install dev backend frontend test lint

install:
	cd backend && uv sync --all-groups
	cd frontend && npm install

dev:
	./scripts/dev.sh

backend:
	cd backend && .venv/bin/uvicorn app.main:app --reload --host 127.0.0.1 --port 8011

frontend:
	cd frontend && npm run dev -- --host 127.0.0.1

test:
	cd backend && .venv/bin/pytest
	cd frontend && npm run test

lint:
	cd backend && .venv/bin/ruff check .
	cd frontend && npm run lint

