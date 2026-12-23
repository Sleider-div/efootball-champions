from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import get_db

router = APIRouter(prefix="/matches", tags=["results"])


class Result(BaseModel):
    home_goals: int = Field(ge=0, le=99)
    away_goals: int = Field(ge=0, le=99)


@router.put("/{match_id}/result")
def set_result(match_id: int, data: Result, db: Session = Depends(get_db)):
    row = db.execute(text("""
        UPDATE matches
        SET home_goals = :home_goals, away_goals = :away_goals,
            status = 'confirmed', played_at = now()
        WHERE id = :id RETURNING id
    """), {"id": match_id, **data.model_dump()}).first()
    if row is None:
        raise HTTPException(404, "El partido no existe")
    db.commit()
    return {"match_id": match_id, **data.model_dump()}
