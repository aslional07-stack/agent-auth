#!/usr/bin/env bash
# Panel + API tek portta (herkese açık link için ngrok/Render)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PORT="${PORT:-8000}"

echo "=== Agent-Auth: herkese açık demo derlemesi ==="

if command -v npm >/dev/null 2>&1; then
  echo "→ Panel derleniyor..."
  cd "$ROOT/dashboard"
  npm install --silent 2>/dev/null || npm install
  npm run build
else
  echo "UYARI: npm yok — sadece API başlatılacak (panel için npm kurun)"
fi

cd "$ROOT/backend"
if [[ ! -d .venv ]]; then
  python3 -m venv .venv
  .venv/bin/pip install -q -r requirements.txt
fi

echo ""
echo "  Yerel demo:  http://127.0.0.1:${PORT}/?jury=1"
echo "  Jüri yolu:   http://127.0.0.1:${PORT}/juri"
echo "  API:         http://127.0.0.1:${PORT}/docs"
echo ""
echo "  Herkese açık link için başka terminalde: ngrok http ${PORT}"
echo ""

exec .venv/bin/uvicorn app.main:app --host 0.0.0.0 --port "$PORT"
