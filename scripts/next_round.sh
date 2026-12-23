#!/usr/bin/env bash
# Genera la siguiente jornada, publica y muestra los partidos
set -euo pipefail
KEY=$(grep '^ADMIN_KEY=' .env | cut -d= -f2)

curl --fail-with-body -sS -X POST http://localhost:8000/tournaments/1/matchdays \
  -H "X-Admin-Key: $KEY"
echo
./scripts/publish.sh
./scripts/pending.sh
