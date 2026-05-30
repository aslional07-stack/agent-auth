#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

setup_backend() {
  cd "$ROOT/backend"
  if [[ ! -d .venv ]]; then
    python3 -m venv .venv
    .venv/bin/pip install -q -r requirements.txt
  fi
}

echo "Agent-Auth başlatılıyor..."
setup_backend

cd "$ROOT/backend"
.venv/bin/uvicorn app.main:app --reload --port 8000 &
BACKEND_PID=$!

cd "$ROOT/dashboard"
if [[ ! -d node_modules ]]; then
  npm install
fi
npm run dev &
DASH_PID=$!

echo ""
echo "  API:       http://127.0.0.1:8000/docs"
echo "  Dashboard: http://localhost:5173"
echo ""
echo "Durdurmak için: kill $BACKEND_PID $DASH_PID"

wait
