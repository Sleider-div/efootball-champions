import os

from sqlalchemy import URL, create_engine
from sqlalchemy.orm import DeclarativeBase, Session

url = URL.create(
    "postgresql+psycopg",
    username="champions_admin",
    password=os.environ["DB_PASSWORD"],
    host="db",
    port=5432,
    database="efootball_champions",
)

engine = create_engine(url, pool_pre_ping=True)


class Base(DeclarativeBase):
    pass


def get_db():
    with Session(engine) as session:
        yield session
