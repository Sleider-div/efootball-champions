#!/usr/bin/env bash
set -euo pipefail
T=$(cat torneo.txt 2>/dev/null || echo 1)
docker compose exec -T -e T="$T" -e J=7 api python < scripts/draw.py
./scripts/publish.sh
