from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db

router = APIRouter(prefix="/tournaments", tags=["tournaments"])


class TournamentCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    season: str | None = Field(default=None, max_length=50)


class Registration(BaseModel):
    player_id: int


@router.post("", status_code=201)
def create_tournament(data: TournamentCreate, db: Session = Depends(get_db)):
    query = text("INSERT INTO tournaments (name, season) VALUES (:name, :season) RETURNING *")
    row = db.execute(query, data.model_dump()).mappings().one()
    db.commit()
    return dict(row)


@router.post("/{tournament_id}/players", status_code=201)
def register_player(tournament_id: int, data: Registration, db: Session = Depends(get_db)):
    params = {"t": tournament_id, "p": data.player_id}

    # FOR UPDATE evita superar el cupo con inscripciones simultáneas
    tournament = db.execute(
        text("SELECT status, max_players FROM tournaments WHERE id = :t FOR UPDATE"), params
    ).first()
    if tournament is None:
        raise HTTPException(404, "El torneo no existe")
    if tournament.status != "draft":
        raise HTTPException(409, "Las inscripciones están cerradas")
    if db.execute(text("SELECT 1 FROM players WHERE id = :p"), params).first() is None:
        raise HTTPException(404, "El jugador no existe")

    total = db.scalar(text("SELECT count(*) FROM tournament_players WHERE tournament_id = :t"), params)
    if total >= tournament.max_players:
        raise HTTPException(409, "El torneo está lleno")

    try:
        db.execute(text("INSERT INTO tournament_players (tournament_id, player_id) VALUES (:t, :p)"), params)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "El jugador ya está inscrito")
    return {"tournament_id": tournament_id, "player_id": data.player_id}


@router.get("/{tournament_id}/players")
def list_registered(tournament_id: int, db: Session = Depends(get_db)):
    query = text("""
        SELECT p.id, p.nickname, tp.registration_status
        FROM tournament_players tp
        JOIN players p ON p.id = tp.player_id
        WHERE tp.tournament_id = :t
        ORDER BY tp.id
    """)
    return [dict(row) for row in db.execute(query, {"t": tournament_id}).mappings()]
