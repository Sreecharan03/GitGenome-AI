import logging

from sqlalchemy import text
from sqlmodel import SQLModel

from app.db.session import engine
# Import models so SQLModel registers their metadata before create_all
from app.models import AnalysisResult, AnalysisJob  # noqa: F401

logger = logging.getLogger(__name__)


async def init_db() -> None:
    """Create all tables if they don't exist. Called once at startup."""
    logger.info("Initialising database tables...")
    SQLModel.metadata.create_all(engine)
    _run_migrations()
    logger.info("Database ready.")


def _run_migrations() -> None:
    """Apply incremental schema changes to existing databases."""
    with engine.connect() as conn:
        for stmt in [
            "ALTER TABLE analysis_jobs ADD COLUMN step TEXT DEFAULT ''",
        ]:
            try:
                conn.execute(text(stmt))
                conn.commit()
            except Exception:
                pass  # Column already exists — safe to ignore
