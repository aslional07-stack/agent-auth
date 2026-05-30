#!/usr/bin/env bash
# Jüri öncesi: API ayakta mı + demo bir kez çalışıyor mu?
set -euo pipefail

API="http://127.0.0.1:8000"
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

echo "=== Agent-Auth Jüri Hazırlık ==="
echo ""

if ! curl -sf "${API}/health" > /dev/null; then
  echo -e "${RED}HATA:${NC} API yanıt vermiyor (${API}/health)"
  echo "Önce çalıştır:"
  echo "  cd backend && source .venv/bin/activate && uvicorn app.main:app --port 8000"
  exit 1
fi
echo -e "${GREEN}OK${NC} API çalışıyor"

echo ""
echo "Demo senaryosu çalıştırılıyor..."
RESP=$(curl -sf -X POST "${API}/api/v1/demo/reset" && curl -sf -X POST "${API}/api/v1/demo/run-travel")
TOTAL=$(echo "$RESP" | python3 -c "import sys,json; print(json.load(sys.stdin).get('total_spent','?'))" 2>/dev/null || echo "?")

if [[ "$TOTAL" == "6450.0" ]] || [[ "$TOTAL" == "6450" ]]; then
  echo -e "${GREEN}OK${NC} Seyahat demo tamamlandı — toplam ${TOTAL} TRY"
else
  echo -e "${RED}UYARI:${NC} Demo yanıtı beklenenden farklı: $RESP"
  exit 1
fi

echo ""
echo -e "${GREEN}Jüri için hazırsın.${NC}"
echo "  Panel (jüri modu): http://localhost:5173/?jury=1"
echo "  API docs:          ${API}/docs"
echo ""
