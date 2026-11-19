.PHONY: install dev backend frontend build

# Install only runtime and build dependencies for both services.
install:
	cd backend && uv sync
	cd frontend && npm install

# Start the local backend and frontend together with clean shutdown handling.
dev:
	./scripts/dev.sh

# Start only the FastAPI service when debugging backend behavior.
backend:
	cd backend && uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8020

# Start only the React development server.
frontend:
	cd frontend && npm run dev

# Verify TypeScript and create the deployable frontend bundle.
build:
	cd frontend && npm run build

