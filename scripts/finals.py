import json
import os
import sys

from sqlalchemy import text

from app.database import engine

T = int(os.environ["T"])
ORDER = [1, 16, 8, 9, 4, 13, 5, 12, 2, 15, 7, 10, 3, 14, 6, 11]
DOUBLE = {0, 1, 2, 3}  # todo menos la final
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

    for column in ("leg1_home", "leg1_away", "leg2_home", "leg2_away"):
        run(f"ALTER TABLE knockout ADD COLUMN IF NOT EXISTS {column} INT")

    if args[0] == "crear":
        total, pending = run("""SELECT count(*), count(*) FILTER (WHERE m.status <> 'confirmed')
            FROM matches m JOIN matchdays d ON d.id = m.matchday_id WHERE d.tournament_id = :t""").one()
        if not total or (pending and "forzar" not in args):
            raise SystemExit("La liga todavía no ha terminado")
        if run("SELECT 1 FROM knockout WHERE tournament_id = :t AND (leg1_home IS NOT NULL OR leg2_home IS NOT NULL)").first():
            raise SystemExit("La fase final ya tiene resultados")
        players = [r.player_id for r in run("SELECT player_id FROM standings WHERE tournament_id = :t ORDER BY pos")]
        if len(players) < 12:
            raise SystemExit("Se necesitan al menos 12 jugadores")
        seed = lambda pos: players[pos - 1] if pos <= len(players) else None
        run("DELETE FROM knockout WHERE tournament_id = :t")
        for i, (a, b) in enumerate([(9, 16), (12, 13), (10, 15), (11, 14)]):
            add(0, i, seed(a), seed(b), (1, i, 1))
        for k, pos in enumerate([8, 5, 7, 6]):
            add(1, k, seed(pos), None, (2, k, 1))
        for k, pos in enumerate([1, 4, 2, 3]):
            add(2, k, seed(pos), None, (3, k // 2, k % 2))
        for k in range(2):
            add(3, k, None, None, (4, 0, k))
        add(4, 0, None, None)
        for row in run("SELECT * FROM knockout WHERE tournament_id = :t AND round = 0 AND away_id IS NULL").all():
            run("UPDATE knockout SET winner_id = home_id WHERE id = :id", id=row.id)
            advance(row.next_round, row.next_slot, row.next_side, row.home_id)

    elif args[0] in ("resultado", "vuelta"):
        match_id, first, second = map(int, args[1:4])
        row = run("SELECT * FROM knockout WHERE id = :id AND tournament_id = :t", id=match_id).first()
        if row is None or row.home_id is None or row.away_id is None:
            raise SystemExit("Ese partido no existe o faltan rivales")
        double = row.round in DOUBLE
        if args[0] == "vuelta" and not double:
            raise SystemExit("Ese cruce es a partido único: usa resultado")
        if run("""SELECT 1 FROM knockout WHERE tournament_id = :t AND round = :r AND slot = :s
                  AND (leg1_home IS NOT NULL OR leg2_home IS NOT NULL)""",
               r=row.next_round, s=row.next_slot).first():
            raise SystemExit("El siguiente partido ya se jugó: no se puede cambiar")
        legs = [row.leg1_home, row.leg1_away, row.leg2_home, row.leg2_away]
        start = 2 if args[0] == "vuelta" else 0
        legs[start:start + 2] = [first, second]
        total_home = total_away = winner = None
        if legs[0] is not None and (not double or legs[2] is not None):
            total_home = legs[0] + (legs[2] or 0)
            total_away = legs[1] + (legs[3] or 0)
            if total_home != total_away:
                winner = row.home_id if total_home > total_away else row.away_id
            elif len(args) > 4 and args[4] in ("1", "2"):
                winner = row.home_id if args[4] == "1" else row.away_id
            else:
                raise SystemExit("Empate: añade 1 o 2 según quién ganó en penales")
        run("""UPDATE knockout SET leg1_home = :a, leg1_away = :b, leg2_home = :c, leg2_away = :d,
               home_goals = :h, away_goals = :v, winner_id = :w WHERE id = :id""",
            a=legs[0], b=legs[1], c=legs[2], d=legs[3], h=total_home, v=total_away, w=winner, id=match_id)
        if row.next_round is not None:
            advance(row.next_round, row.next_slot, row.next_side, winner)

    rows = [dict(r) for r in run("""
        SELECT k.id, k.round, h.nickname AS home, a.nickname AS away,
               k.leg1_home, k.leg1_away, k.leg2_home, k.leg2_away, k.home_goals, k.away_goals, w.nickname AS winner
        FROM knockout k
        LEFT JOIN players h ON h.id = k.home_id
        LEFT JOIN players a ON a.id = k.away_id
        LEFT JOIN players w ON w.id = k.winner_id
        WHERE k.tournament_id = :t ORDER BY k.round, k.slot""").mappings()]

if args[0] == "ver":
    for m in rows:
        print(f"ID {m['id']}: {m['home'] or '?'} vs {m['away'] or '?'}", file=sys.stderr)
print(json.dumps(rows))
