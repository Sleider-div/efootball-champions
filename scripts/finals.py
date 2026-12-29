import json
import os
import sys

from sqlalchemy import text

from app.database import engine

T = int(os.environ["T"])
ORDER = [1, 16, 8, 9, 4, 13, 5, 12, 2, 15, 7, 10, 3, 14, 6, 11]
args = sys.argv[1:] or ["ver"]

with engine.begin() as db:
    def run(sql, **params):
        return db.execute(text(sql), {"t": T, **params})

    def advance(round_, slot, side, player):
        column = "home_id" if side == 0 else "away_id"
        run(f"UPDATE knockout SET {column} = :p WHERE tournament_id = :t AND round = :r AND slot = :s",
            p=player, r=round_, s=slot)

    def add(round_, slot, home, away, target=None):
        next_round, next_slot, side = target or (None, None, None)
        run("""INSERT INTO knockout (tournament_id, round, slot, home_id, away_id, next_round, next_slot, next_side)
               VALUES (:t, :r, :s, :h, :a, :nr, :ns, :side)""",
            r=round_, s=slot, h=home, a=away, nr=next_round, ns=next_slot, side=side)

    run("""CREATE TABLE IF NOT EXISTS knockout (
        id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
        tournament_id BIGINT REFERENCES tournaments(id), round INT, slot INT,
        home_id BIGINT REFERENCES players(id), away_id BIGINT REFERENCES players(id),
        home_goals INT, away_goals INT, winner_id BIGINT REFERENCES players(id),
        next_round INT, next_slot INT, next_side INT,
        UNIQUE (tournament_id, round, slot))""")

    if args[0] == "crear":
        total, pending = run("""SELECT count(*), count(*) FILTER (WHERE m.status <> 'confirmed')
            FROM matches m JOIN matchdays d ON d.id = m.matchday_id WHERE d.tournament_id = :t""").one()
        if not total or pending:
            raise SystemExit("La liga todavía no ha terminado")
        if run("SELECT 1 FROM knockout WHERE tournament_id = :t AND home_goals IS NOT NULL").first():
            raise SystemExit("La fase final ya tiene resultados")
        players = [r.player_id for r in run("SELECT player_id FROM standings WHERE tournament_id = :t ORDER BY pos")]
        n = len(players)
        if not 9 <= n <= 24:
            raise SystemExit("Se necesitan entre 9 y 24 jugadores")
        ties = max(0, n - 16)
        direct = 16 - ties
        seeds = {s: players[s - 1] for s in range(1, min(n, direct) + 1)}

        run("DELETE FROM knockout WHERE tournament_id = :t")
        for i in range(ties):
            index = ORDER.index(direct + i + 1)
            add(0, i, players[direct + i], players[n - 1 - i], (1, index // 2, index % 2))
        for k in range(8):
            add(1, k, seeds.get(ORDER[2 * k]), seeds.get(ORDER[2 * k + 1]), (2, k // 2, k % 2))
        for r in (2, 3, 4):
            for k in range(2 ** (4 - r)):
                add(r, k, None, None, (r + 1, k // 2, k % 2) if r < 4 else None)
        if n < 16:  # quien no tiene rival avanza solo
            free = run("SELECT * FROM knockout WHERE tournament_id = :t AND round = 1 AND away_id IS NULL").all()
            for row in free:
                run("UPDATE knockout SET winner_id = home_id WHERE id = :id", id=row.id)
                advance(row.next_round, row.next_slot, row.next_side, row.home_id)

    elif args[0] == "resultado":
        match_id, home, away = map(int, args[1:4])
        row = run("SELECT * FROM knockout WHERE id = :id AND tournament_id = :t", id=match_id).first()
        if row is None or row.home_id is None or row.away_id is None:
            raise SystemExit("Ese partido no existe o faltan rivales")
        if home == away and (len(args) < 5 or args[4] not in ("1", "2")):
            raise SystemExit("Empate: añade 1 o 2 según quién ganó en penales")
        first = home > away if home != away else args[4] == "1"
        winner = row.home_id if first else row.away_id
        if run("""SELECT 1 FROM knockout WHERE tournament_id = :t AND round = :r AND slot = :s
                  AND home_goals IS NOT NULL""", r=row.next_round, s=row.next_slot).first():
            raise SystemExit("El siguiente partido ya se jugó: no se puede cambiar")
        run("UPDATE knockout SET home_goals = :h, away_goals = :a, winner_id = :w WHERE id = :id",
            h=home, a=away, w=winner, id=match_id)
        if row.next_round is not None:
            advance(row.next_round, row.next_slot, row.next_side, winner)

    rows = [dict(r) for r in run("""
        SELECT k.id, k.round, h.nickname AS home, a.nickname AS away,
               k.home_goals, k.away_goals, w.nickname AS winner
        FROM knockout k
        LEFT JOIN players h ON h.id = k.home_id
        LEFT JOIN players a ON a.id = k.away_id
        LEFT JOIN players w ON w.id = k.winner_id
        WHERE k.tournament_id = :t ORDER BY k.round, k.slot""").mappings()]

if args[0] == "ver":
    for m in rows:
        print(f"ID {m['id']}: {m['home'] or '?'} vs {m['away'] or '?'}", file=sys.stderr)
print(json.dumps(rows))
