"""
SQLAlchemy engine/session + helpers.

Keeps DB bootstrapping isolated from FastAPI app creation.
Avoids importing any app models here to prevent circular imports.
"""
from __future__ import annotations

from pathlib import Path
from typing import Generator
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, declarative_base
from .config import settings


def _resolve_sqlite_url(raw: str) -> str:
    """
    Ensure 'sqlite:///./file.db' becomes an absolute path rooted at the service dir.
    This prevents DB files being created in random working directories during dev.
    """
    if raw.startswith("sqlite:///"):
        file_path = raw.replace("sqlite:///", "", 1)
        p = Path(file_path)
        if not p.is_absolute():
            service_root = Path(__file__).resolve().parents[2]  # .../services/testing-co-pilot
            abs_path = (service_root / p).resolve()
            return "sqlite:///" + abs_path.as_posix()
    return raw


DATABASE_URL = _resolve_sqlite_url(settings.database_url)
CONNECT_ARGS = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, echo=False, future=True, connect_args=CONNECT_ARGS)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False, future=True)
Base = declarative_base()


def get_db() -> Generator:
    """
    FastAPI dependency that yields a SQLAlchemy session and closes it.
    Usage in route:  def fn(db: Session = Depends(get_db)): ...
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
# Ensure SQLite enforces foreign keys
@event.listens_for(engine, "connect")
def _set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
