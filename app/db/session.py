from typing import Generator

from sqlmodel import Session, create_engine

from app.core.config import DB_PATH

DATABASE_URL = f"sqlite:///{DB_PATH}"

# check_same_thread=False is required for SQLite with FastAPI's threading model
engine = create_engine(
    DATABASE_URL,
    echo=False,
    connect_args={"check_same_thread": False},
)


def get_session() -> Generator[Session, None, None]:
    """FastAPI dependency — yields a database session per request."""
    with Session(engine) as session:
        yield session
