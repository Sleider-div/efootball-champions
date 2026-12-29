import os
import random
from collections import Counter

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import engine
from app.services.pairing import pair

t, rounds = int(os.environ["T"]), int(os.environ["J"])
resting = {6: 1, 7: 3}[rounds]  # descansos por jornada

with Session(engine) as db, db.begin():
    mine = "SELECT id FROM matchdays WHERE tournament_id = :t"
    if db.scalar(text(f"SELECT count(*) FROM matches WHERE status = 'confirmed' AND matchday_id IN ({mine})"), {"t": t}):
        raise SystemExit("Ya hay resultados: no se puede volver a sortear")
    players = list(db.scalars(text("SELECT player_id FROM tournament_players WHERE tournament_id = :t"), {"t": t}))
    if len(players) != 21:
        raise SystemExit(f"Se necesitan 21 inscritos (hay {len(players)})")

    db.execute(text(f"DELETE FROM matches WHERE matchday_id IN ({mine})"), {"t": t})
    db.execute(text("DELETE FROM matchdays WHERE tournament_id = :t"), {"t": t})

    random.shuffle(players)

    # Xavier (ID 83) descansa en la jornada 1
    xavier_id = 83

    if xavier_id not in players:
        raise SystemExit("Xavier (ID 83) no está inscrito en este torneo")

    players.remove(xavier_id)
    players.insert(0, xavier_id)

    played, home = set(), Counter()
    for r in range(rounds):
        rest = set(players[r * resting:(r + 1) * resting])
        active = [p for p in players if p not in rest]
        random.shuffle(active)
        matches = pair(active, played)
        if matches is None or len(matches) != 9:
            raise SystemExit(
                f"No se pudieron generar 9 partidos en la jornada {r + 1}"
            )

        day = db.scalar(text(
            "INSERT INTO matchdays (tournament_id, round_number) VALUES (:t, :n) RETURNING id"
        ), {"t": t, "n": r + 1})
        for a, b in matches:
            played.add(frozenset((a, b)))
            if home[a] > home[b]:
                a, b = b, a
            home[a] += 1
            db.execute(text(
                "INSERT INTO matches (matchday_id, home_player_id, away_player_id) VALUES (:d, :a, :b)"
            ), {"d": day, "a": a, "b": b})

    db.execute(text("UPDATE tournaments SET status = 'active' WHERE id = :t"), {"t": t})
    print(f"Sorteo listo: {rounds} jornadas")
