#!/usr/bin/env bash
# Jüri linki için tek komut — npm gerekmez
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PORT="${PORT:-8000}"

cd "$ROOT/backend"
if [[ ! -d .venv ]]; then
  python3 -m venv .venv
  .venv/bin/pip install -q -r requirements.txt
fi

# Eski süreç varsa portu boşalt
if lsof -ti:"$PORT" >/dev/null 2>&1; then
  echo "Port $PORT kullanımda — yeniden başlatılıyor..."
  kill $(lsof -ti:"$PORT") 2>/dev/null || true
  sleep 1
fi

echo ""
echo "  ✓ Jüri menü:    http://127.0.0.1:${PORT}/juri"
echo "  ✓ Tam demo:     http://127.0.0.1:${PORT}/juri/canli"
echo "  ✓ Kullanıcı:    http://127.0.0.1:${PORT}/juri/kullanici"
echo "  ✓ Kod/Sistem:   http://127.0.0.1:${PORT}/juri/kod"
echo "  ✓ API:          http://127.0.0.1:${PORT}/docs"
echo ""
echo "  Herkese açık link (başka terminal):"
echo "    ngrok http ${PORT}"
echo "  Sonra jüriye ver: https://XXXX.ngrok-free.app/juri"
echo ""

exec .venv/bin/uvicorn app.main:app --host 0.0.0.0 --port "$PORT" --reload
