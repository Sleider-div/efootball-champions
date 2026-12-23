import random

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import engine

with Session(engine) as db, db.begin():
    if db.scalar(text("""
        SELECT count(*) FROM matches m JOIN matchdays d ON d.id = m.matchday_id
        WHERE d.tournament_id = 1 AND m.status = 'confirmed'
    """)):
        raise SystemExit("Ya hay resultados: no se puede volver a sortear")

    players = list(db.scalars(text("SELECT player_id FROM tournament_players WHERE tournament_id = 1")))
    if len(players) != 36:
        raise SystemExit("Se necesitan 36 inscritos")

    db.execute(text("DELETE FROM matches WHERE matchday_id IN (SELECT id FROM matchdays WHERE tournament_id = 1)"))
    db.execute(text("DELETE FROM matchdays WHERE tournament_id = 1"))

    random.shuffle(players)
    fixed, *ring = players
    rounds = []
    for shift in random.sample(range(35), 8):
        table = [fixed, *ring[shift:], *ring[:shift]]
        rivals = {}
        for a, b in zip(table[:18], reversed(table[18:])):
            rivals[a], rivals[b] = b, a
        rounds.append(rivals)

    for first in (0, 2, 4, 6):
        a, b = rounds[first], rounds[first + 1]
        games, seen = ([], []), set()
        for player in players:
            while player not in seen:
                rival = a[player]
                games[0].append((player, rival))
                games[1].append((rival, b[rival]))
                seen |= {player, rival}
                player = b[rival]

        for number, matches in enumerate(games, first + 1):
            day = db.scalar(text(
                "INSERT INTO matchdays (tournament_id, round_number) VALUES (1, :n) RETURNING id"
            ), {"n": number})
            random.shuffle(matches)
            for home, away in matches:
                db.execute(text(
                    "INSERT INTO matches (matchday_id, home_player_id, away_player_id) VALUES (:d, :h, :a)"
                ), {"d": day, "h": home, "a": away})

    db.execute(text("UPDATE tournaments SET status = 'active' WHERE id = 1"))
    print("Sorteo listo: 8 jornadas, 144 partidos")
