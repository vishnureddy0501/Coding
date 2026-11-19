#!/usr/bin/env bash
# Start both development services and stop both when the terminal closes.

set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKEND_PORT="8020"
FRONTEND_PORT="5190"

# Explain port conflicts before either framework prints a long startup trace.
check_port() {
  local port="$1"
  local service="$2"
  if lsof -nP -iTCP:"${port}" -sTCP:LISTEN >/dev/null 2>&1; then
    echo "${service} cannot start: port ${port} is already in use."
    echo "Run: lsof -nP -iTCP:${port} -sTCP:LISTEN"
    exit 1
  fi
}

# Terminate child services so reload processes are not left behind.
cleanup() {
  trap - EXIT INT TERM
  if [[ -n "${BACKEND_PID:-}" ]]; then
    kill "${BACKEND_PID}" 2>/dev/null || true
  fi
  if [[ -n "${FRONTEND_PID:-}" ]]; then
    kill "${FRONTEND_PID}" 2>/dev/null || true
  fi
  wait 2>/dev/null || true
}

check_port "${BACKEND_PORT}" "Backend"
check_port "${FRONTEND_PORT}" "Frontend"
trap cleanup EXIT INT TERM

(
  cd "${PROJECT_DIR}/backend"
  uv run uvicorn app.main:app --reload --host 127.0.0.1 --port "${BACKEND_PORT}"
) &
BACKEND_PID=$!

(
  cd "${PROJECT_DIR}/frontend"
  npm run dev -- --port "${FRONTEND_PORT}"
) &
FRONTEND_PID=$!

echo "Backend: http://127.0.0.1:${BACKEND_PORT}"
echo "Frontend: http://127.0.0.1:${FRONTEND_PORT}"
echo "Press Ctrl+C to stop both services."

# Bash 3 compatible monitoring: leaving the loop triggers cleanup of the surviving service.
while kill -0 "${BACKEND_PID}" 2>/dev/null && kill -0 "${FRONTEND_PID}" 2>/dev/null; do
  sleep 1
done

