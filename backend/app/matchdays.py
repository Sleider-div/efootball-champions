import random
from collections import Counter

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.pairing import pair

router = APIRouter(prefix="/tournaments", tags=["matchdays"])


@router.post("/{tournament_id}/matchdays", status_code=201)
def generate_matchday(tournament_id: int, db: Session = Depends(get_db)):
    params = {"t": tournament_id}
    if db.execute(text("SELECT 1 FROM tournaments WHERE id = :t FOR UPDATE"), params).first() is None:
        raise HTTPException(404, "El torneo no existe")

    players = list(db.scalars(text("SELECT player_id FROM tournament_players WHERE tournament_id = :t"), params))
    last = db.scalar(text("SELECT coalesce(max(round_number), 0) FROM matchdays WHERE tournament_id = :t"), params)
    if len(players) < 2 or len(players) % 2:
        raise HTTPException(409, "Se necesita un número par de jugadores")
    if last >= min(8, len(players) - 1):
        raise HTTPException(409, "Ya se generaron todas las jornadas")

    matches = db.execute(text("""
        SELECT m.home_player_id, m.away_player_id, m.home_goals, m.away_goals, m.status
        FROM matches m JOIN matchdays d ON d.id = m.matchday_id
        WHERE d.tournament_id = :t
    """), params).all()
    if any(m.status != "confirmed" for m in matches):
        raise HTTPException(409, f"La jornada {last} aún no ha terminado")

    # Valores: [puntos, diferencia de goles, goles a favor, victorias]
    stats = {p: [0, 0, 0, 0] for p in players}
    played, home_count = set(), Counter()
    for home, away, home_goals, away_goals, _ in matches:
        played.add(frozenset((home, away)))
        home_count[home] += 1
        for player, scored, conceded in ((home, home_goals, away_goals), (away, away_goals, home_goals)):
            s = stats[player]
            s[0] += 3 if scored > conceded else int(scored == conceded)
            s[1] += scored - conceded
            s[2] += scored
            s[3] += int(scored > conceded)

    random.shuffle(players)
    players.sort(key=stats.get, reverse=True)
    pairs = pair(players, played)
    if pairs is None:
        raise HTTPException(409, "No hay emparejamientos sin repetir rivales")

    matchday_id = db.scalar(text(
        "INSERT INTO matchdays (tournament_id, round_number) VALUES (:t, :r) RETURNING id"
    ), {"t": tournament_id, "r": last + 1})
    for a, b in pairs:
        if home_count[a] > home_count[b]:
            a, b = b, a
        db.execute(text(
            "INSERT INTO matches (matchday_id, home_player_id, away_player_id) VALUES (:d, :a, :b)"
        ), {"d": matchday_id, "a": a, "b": b})
    db.execute(text("UPDATE tournaments SET status = 'active' WHERE id = :t"), params)
    db.commit()
    return {"round": last + 1, "matches": len(pairs)}


@router.get("/{tournament_id}/matchdays/{round_number}")
def get_matchday(tournament_id: int, round_number: int, db: Session = Depends(get_db)):
    rows = db.execute(text("""
        SELECT m.id, h.nickname AS home, a.nickname AS away, m.home_goals, m.away_goals, m.status
        FROM matches m
        JOIN matchdays d ON d.id = m.matchday_id
        JOIN players h ON h.id = m.home_player_id
        JOIN players a ON a.id = m.away_player_id
        WHERE d.tournament_id = :t AND d.round_number = :r
        ORDER BY m.id
    """), {"t": tournament_id, "r": round_number}).mappings()
    return [dict(row) for row in rows]


@router.get("/{tournament_id}/standings")
def get_standings(tournament_id: int, db: Session = Depends(get_db)):
    query = text("SELECT * FROM standings WHERE tournament_id = :t ORDER BY pos")
    return [dict(row) for row in db.execute(query, {"t": tournament_id}).mappings()]
