#!/usr/bin/env bash
# Uso: ./scripts/result.sh ID GOLES_LOCAL GOLES_VISITANTE
set -euo pipefail
KEY=$(grep '^ADMIN_KEY=' .env | cut -d= -f2)

curl -sS -X PUT "http://localhost:8000/matches/$1/result" \
  -H "Content-Type: application/json" \
  -H "X-Admin-Key: $KEY" \
  -d "{\"home_goals\": $2, \"away_goals\": $3}"
echo
