import threading
from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import settings

engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False},  # SQLite-specific
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

_init_lock = threading.Lock()
_db_initialized = False


class Base(DeclarativeBase):
    pass


def init_db() -> None:
    """Create tables if they do not exist. Safe to call multiple times."""
    global _db_initialized

    if _db_initialized:
        return

    with _init_lock:
        if _db_initialized:
            return

        # Import models so they are registered on Base.metadata
        from app.expenses import models as _expense_models  # noqa: F401

        Base.metadata.create_all(bind=engine)
        _db_initialized = True


def get_db() -> Generator[Session, None, None]:
    init_db()
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
