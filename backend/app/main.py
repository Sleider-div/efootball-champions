from datetime import datetime

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import BigInteger, DateTime, Identity, String, func, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Mapped, Session, mapped_column

from app.database import Base, get_db
from app.security import admin_only
from app.results import router as results_router
from app.matchdays import router as matchdays_router
from app.tournaments import router as tournaments_router

app = FastAPI(title="eFootball Champions API", version="0.2.0")
app.middleware("http")(admin_only)
app.include_router(results_router)
app.include_router(matchdays_router)
app.include_router(tournaments_router)


class Player(Base):
    __tablename__ = "players"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    nickname: Mapped[str] = mapped_column(String(50))
    konami_id: Mapped[str | None] = mapped_column(String(100), unique=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class PlayerCreate(BaseModel):
    nickname: str = Field(min_length=1, max_length=50)
    konami_id: str | None = Field(default=None, min_length=1, max_length=100)


class PlayerOut(PlayerCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime


@app.get("/health")
def health(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"status": "healthy", "database": "connected"}


@app.post("/players", response_model=PlayerOut, status_code=201)
def create_player(data: PlayerCreate, db: Session = Depends(get_db)):
    player = Player(**data.model_dump())
    db.add(player)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Ese konami_id ya está registrado")
    db.refresh(player)
    return player


@app.get("/players", response_model=list[PlayerOut])
def list_players(db: Session = Depends(get_db)):
    return db.scalars(select(Player).order_by(Player.id)).all()
