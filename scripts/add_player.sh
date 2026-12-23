#!/usr/bin/env bash
# Uso: ./scripts/add_player.sh "Apodo"
set -euo pipefail
KEY=$(grep '^ADMIN_KEY=' .env | cut -d= -f2)

post() {
  curl -fsS -X POST "http://localhost:8000$1" \
    -H "X-Admin-Key: $KEY" -H "Content-Type: application/json" -d "$2"
}

BODY=$(python3 -c 'import json,sys; print(json.dumps({"nickname": sys.argv[1]}))' "$1")
ID=$(post /players "$BODY" | python3 -c 'import json,sys; print(json.load(sys.stdin)["id"])')
post /tournaments/1/players "{\"player_id\": $ID}"
echo
