#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

echo "→ Agent-Auth demo senaryosu çalıştırılıyor..."
curl -s -X POST "http://127.0.0.1:8000/api/v1/demo/reset" > /dev/null || true
curl -s -X POST "http://127.0.0.1:8000/api/v1/demo/run-travel" | python3 -m json.tool
