#!/usr/bin/env bash
set -euo pipefail

project_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if [[ -f "$project_dir/.env" ]]; then
  set -a
  # shellcheck disable=SC1091
  source "$project_dir/.env"
  set +a
fi

task_agent_backend_port="${BACKEND_PORT:-8011}"
task_agent_frontend_port="${FRONTEND_PORT:-5173}"

port_in_use() {
  local task_agent_port="$1"
  command -v lsof >/dev/null 2>&1 \
    && lsof -nP -iTCP:"$task_agent_port" -sTCP:LISTEN -t >/dev/null 2>&1
}

backend_in_use=false
frontend_in_use=false
port_in_use "$task_agent_backend_port" && backend_in_use=true
port_in_use "$task_agent_frontend_port" && frontend_in_use=true

if [[ "$backend_in_use" == true && "$frontend_in_use" == true ]]; then
  echo "Task Agent is already running:"
  echo "  App:      http://127.0.0.1:$task_agent_frontend_port"
  echo "  API docs: http://127.0.0.1:$task_agent_backend_port/docs"
  exit 0
fi

if [[ "$backend_in_use" == true || "$frontend_in_use" == true ]]; then
  echo "Cannot start Task Agent because a required port is already in use." >&2
  [[ "$backend_in_use" == true ]] && echo "  Port $task_agent_backend_port: FastAPI" >&2
  [[ "$frontend_in_use" == true ]] && echo "  Port $task_agent_frontend_port: React/Vite" >&2
  echo "Stop the process using that port, then run 'make dev' again." >&2
  exit 1
fi

cleanup() {
  jobs -pr | xargs -r kill 2>/dev/null || true
}
trap cleanup EXIT INT TERM

(cd "$project_dir/backend" && .venv/bin/uvicorn app.main:app --reload --host 127.0.0.1 --port "$task_agent_backend_port") &
(cd "$project_dir/frontend" && VITE_API_URL="http://127.0.0.1:$task_agent_backend_port/api/v1" npm run dev -- --host 127.0.0.1 --port "$task_agent_frontend_port") &

wait

