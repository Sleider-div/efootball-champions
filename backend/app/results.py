from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import get_db

router = APIRouter(prefix="/matches", tags=["results"])


class Report(BaseModel):
    player_id: int
    home_goals: int = Field(ge=0, le=99)
    away_goals: int = Field(ge=0, le=99)


class Confirmation(BaseModel):
    player_id: int


def lock_match(db: Session, match_id: int, player_id: int, expected: str):
    match = db.execute(text(
        "SELECT home_player_id, away_player_id, status FROM matches WHERE id = :m FOR UPDATE"
    ), {"m": match_id}).first()
    if match is None:
        raise HTTPException(404, "El partido no existe")
    if player_id not in (match.home_player_id, match.away_player_id):
        raise HTTPException(403, "No participas en este partido")
    if match.status != expected:
        raise HTTPException(409, f"El partido está en estado {match.status}")


@router.post("/{match_id}/report", status_code=201)
def report(match_id: int, data: Report, db: Session = Depends(get_db)):
    lock_match(db, match_id, data.player_id, "scheduled")
    db.execute(text("""
        INSERT INTO match_reports (match_id, reported_by, home_goals, away_goals)
        VALUES (:m, :player_id, :home_goals, :away_goals)
    """), {"m": match_id, **data.model_dump()})
    db.execute(text("UPDATE matches SET status = 'reported' WHERE id = :m"), {"m": match_id})
    db.commit()
    return {"status": "reported"}


@router.post("/{match_id}/confirm")
def confirm(match_id: int, data: Confirmation, db: Session = Depends(get_db)):
    lock_match(db, match_id, data.player_id, "reported")
    result = db.execute(text(
        "SELECT id, reported_by, home_goals, away_goals FROM match_reports "
        "WHERE match_id = :m ORDER BY id DESC LIMIT 1"
    ), {"m": match_id}).one()
    if result.reported_by == data.player_id:
        raise HTTPException(403, "Debe confirmar tu rival")
    db.execute(text("""
        UPDATE matches SET home_goals = :h, away_goals = :a, status = 'confirmed', played_at = now()
        WHERE id = :m
    """), {"m": match_id, "h": result.home_goals, "a": result.away_goals})
    db.execute(text("UPDATE match_reports SET opponent_confirmed = TRUE WHERE id = :r"), {"r": result.id})
    db.commit()
    return {"status": "confirmed"}
