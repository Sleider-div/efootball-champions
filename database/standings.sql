CREATE OR REPLACE VIEW standings AS
WITH results AS (
    SELECT d.tournament_id, r.player_id, r.gf, r.gc
    FROM matches m
    JOIN matchdays d ON d.id = m.matchday_id
    CROSS JOIN LATERAL (VALUES
        (m.home_player_id, m.home_goals, m.away_goals),
        (m.away_player_id, m.away_goals, m.home_goals)
    ) AS r(player_id, gf, gc)
    WHERE m.status = 'confirmed'
),
totals AS (
    SELECT tp.tournament_id, p.id AS player_id, p.nickname,
           count(r.player_id) AS pj,
           count(*) FILTER (WHERE r.gf > r.gc) AS g,
           count(*) FILTER (WHERE r.gf = r.gc) AS e,
           count(*) FILTER (WHERE r.gf < r.gc) AS p,
           coalesce(sum(r.gf), 0) AS gf,
           coalesce(sum(r.gc), 0) AS gc
    FROM tournament_players tp
    JOIN players p ON p.id = tp.player_id
    LEFT JOIN results r ON r.tournament_id = tp.tournament_id AND r.player_id = tp.player_id
    GROUP BY tp.tournament_id, p.id, p.nickname
),
ranked AS (
    SELECT *, gf - gc AS dg, g * 3 + e AS pts,
           row_number() OVER (
               PARTITION BY tournament_id
               ORDER BY g * 3 + e DESC, gf - gc DESC, gf DESC, g DESC, player_id
           ) AS pos
    FROM totals
)
SELECT *,
       CASE WHEN pos <= least(16, 32 - count(*) OVER (PARTITION BY tournament_id)) THEN 'clasificado'
            WHEN pos <= 24 THEN 'playoffs'
            ELSE 'eliminado' END AS zona
FROM ranked;
