#!/usr/bin/env bash
# Start the API on 127.0.0.1:8000 and the web app on 127.0.0.1:3000.
# Secrets are passed only to the API process.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
if [[ -f "$ROOT/.env" ]]; then
  set -a
  # shellcheck disable=SC1091
  source "$ROOT/.env"
  set +a
fi

API_PID=""
WEB_PID=""
cleanup() {
  if [[ -n "$WEB_PID" ]]; then kill "$WEB_PID" 2>/dev/null || true; fi
  if [[ -n "$API_PID" ]]; then kill "$API_PID" 2>/dev/null || true; fi
}
trap cleanup EXIT

cd "$ROOT/services/api"
SWIGGY_MODE="${SWIGGY_MODE:-}" \
SWIGGY_ACCESS_TOKEN="${SWIGGY_ACCESS_TOKEN:-}" \
LLM_API_KEY="${LLM_API_KEY:-}" \
LLM_BASE_URL="${LLM_BASE_URL:-}" \
LLM_MODEL="${LLM_MODEL:-}" \
  .venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000 &
API_PID=$!

cd "$ROOT/apps/web"
env -u SWIGGY_ACCESS_TOKEN -u LLM_API_KEY \
  API_PROXY_URL="${API_PROXY_URL:-http://127.0.0.1:8000}" \
  npm run dev &
WEB_PID=$!

wait "$API_PID" "$WEB_PID"
