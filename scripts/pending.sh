#!/usr/bin/env bash
# Lista los partidos sin resultado (listo para copiar a WhatsApp)
set -euo pipefail

docker compose exec -T db psql -U champions_admin -d efootball_champions -tA << 'SQL'
SELECT format('J%s · ID %s: %s vs %s', d.round_number, m.id, h.nickname, a.nickname)
FROM matches m
JOIN matchdays d ON d.id = m.matchday_id
JOIN players h ON h.id = m.home_player_id
JOIN players a ON a.id = m.away_player_id
WHERE d.tournament_id = 1 AND m.status <> 'confirmed'
ORDER BY m.id;
SQL
