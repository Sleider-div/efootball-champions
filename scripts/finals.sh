#!/usr/bin/env bash
# crear | ver | resultado ID GOLES GOLES [1|2 si hay penales]
set -euo pipefail
T=$(cat torneo.txt 2>/dev/null || echo 1)
docker compose exec -T -e T="$T" api python - "$@" < scripts/finals.py > /tmp/finals.json
cp /tmp/finals.json frontend/public/data/finals.json
./scripts/publish.sh
