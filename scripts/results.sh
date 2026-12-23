#!/usr/bin/env bash
# resultados.txt: Jugador;goles;goles;Rival
set -euo pipefail

while IFS=';' read -r a ga gb b || [ -n "$a" ]; do
  [ -n "$a" ] || continue
  found=$(docker compose exec -T db psql -U champions_admin -d efootball_champions -tA -v a="$a" -v b="$b" << 'SQL'
SELECT m.id, lower(h.nickname) = lower(:'a')
FROM matches m
JOIN matchdays d ON d.id = m.matchday_id
JOIN players h ON h.id = m.home_player_id
JOIN players v ON v.id = m.away_player_id
WHERE d.tournament_id = 1
  AND ((lower(h.nickname) = lower(:'a') AND lower(v.nickname) = lower(:'b'))
    OR (lower(h.nickname) = lower(:'b') AND lower(v.nickname) = lower(:'a')));
SQL
)
  if [[ ! $found =~ ^[0-9]+\|[tf]$ ]]; then
    echo "No encontrado o nombre repetido: $a - $b"
    continue
  fi
  if [[ ${found#*|} == f ]]; then tmp=$ga; ga=$gb; gb=$tmp; fi
  ./scripts/result.sh "${found%|*}" "$ga" "$gb" < /dev/null
done < resultados.txt

./scripts/publish.sh
