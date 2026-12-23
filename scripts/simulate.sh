#!/usr/bin/env bash
# Completa el torneo 1 con resultados aleatorios (solo pruebas)
set -euo pipefail

sql() {
  docker compose exec -T db psql -U champions_admin -d efootball_champions -v ON_ERROR_STOP=1 -c "$1"
}

for round in {2..8}; do
  sql "UPDATE matches SET home_goals = floor(random()*5), away_goals = floor(random()*5),
       status = 'confirmed', played_at = now()
       WHERE status = 'scheduled'
       AND matchday_id IN (SELECT id FROM matchdays WHERE tournament_id = 1);"
  if (( round < 8 )); then
    curl -fsS -X POST -H "X-Admin-Key: $(grep ^ADMIN_KEY= .env | cut -d= -f2)" http://localhost:8000/tournaments/1/matchdays
    echo
  fi
done
