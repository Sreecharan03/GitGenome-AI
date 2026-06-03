from fastapi import APIRouter
from sqlmodel import select

from app.dependencies import DBSession
from app.models.analysis import AnalysisResult
from app.services.batch_analysis_service import BatchAnalysisService

router = APIRouter()


@router.get("", summary="List all GitHub profiles that have been analyzed")
async def list_users(session: DBSession):
    """Return distinct github_usernames that have analysis results in the DB."""
    rows = session.exec(
        select(AnalysisResult.github_username).distinct()
    ).all()
    usernames = sorted(set(u for u in rows if u))
    return {"users": usernames}
