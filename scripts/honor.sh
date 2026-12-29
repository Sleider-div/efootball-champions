#!/usr/bin/env bash
# Exporta los campeones de todos los torneos
set -euo pipefail
sql() { docker compose exec -T db psql -U champions_admin -d efootball_champions -tAc "$1"; }
OUT=frontend/public/data/champions.json

if [ "$(sql "SELECT to_regclass('knockout') IS NOT NULL")" = t ]; then
  sql "SELECT coalesce(json_agg(json_build_object('season', t.season, 'name', p.nickname) ORDER BY t.id), '[]')
       FROM knockout k
       JOIN tournaments t ON t.id = k.tournament_id
       JOIN players p ON p.id = k.winner_id
       WHERE k.round = 4" > "$OUT"
else
  echo '[]' > "$OUT"
fi
