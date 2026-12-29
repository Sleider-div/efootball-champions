#!/usr/bin/env bash
# Inscribe los nombres de jugadores.txt (uno por línea)
set -euo pipefail

sql() {
  docker compose exec -T db psql -U champions_admin -d efootball_champions -tA "$@"
}

while IFS= read -r name || [ -n "$name" ]; do
  [ -n "$name" ] || continue
  exists=$(echo "SELECT 1 FROM players WHERE lower(nickname) = lower(:'n') LIMIT 1;" | sql -v n="$name")
  if [ -n "$exists" ]; then
    echo "Ya existe: $name"
  else
    ./scripts/add_player.sh "$name" < /dev/null
  fi
done < jugadores.txt

echo "SELECT count(*) || ' / 21 inscritos' FROM tournament_players WHERE tournament_id = 1;" | sql
./scripts/publish.sh
