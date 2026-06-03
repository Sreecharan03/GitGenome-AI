import logging
from typing import List, Optional

from fastapi import APIRouter, Query
from fastapi.responses import FileResponse
from sqlmodel import select

from app.core.exceptions import AnalysisNotFoundError
from app.dependencies import DBSession, RankingSvc, ExportSvc
from app.models.analysis import AnalysisResult
from app.schemas.analysis import RepositoryAnalysis

logger = logging.getLogger(__name__)
router = APIRouter()


def _load_all_analyses(session: DBSession, username: str = "") -> List[RepositoryAnalysis]:
    stmt = select(AnalysisResult).order_by(AnalysisResult.updated_at.desc())
    if username:
        stmt = stmt.where(AnalysisResult.github_username == username)
    rows = session.exec(stmt).all()
    seen: set = set()
    results = []
    for row in rows:
        if row.repo_name in seen:
            continue
        seen.add(row.repo_name)
        try:
            results.append(RepositoryAnalysis(**row.get_analysis()))
        except Exception as exc:
            logger.warning("Skipping malformed analysis for '%s': %s", row.repo_name, exc)
    return results


@router.get("", response_model=List[RepositoryAnalysis], summary="List all analysis results")
async def list_analyses(
    session: DBSession,
    ranking: RankingSvc,
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    username: str = Query(default=""),
):
    """Return all cached repository analysis results, ranked by overall score."""
    analyses = _load_all_analyses(session, username)
    ranked = ranking.rank_projects([a.model_dump() for a in analyses])
    page = ranked[offset : offset + limit]
    return [RepositoryAnalysis(**r) for r in page]


@router.get("/{repo_name}", response_model=RepositoryAnalysis, summary="Get single repo analysis")
async def get_analysis(repo_name: str, session: DBSession):
    """Return the analysis result for a specific repository."""
    row = session.exec(
        select(AnalysisResult).where(AnalysisResult.repo_name == repo_name)
    ).first()
    if not row:
        raise AnalysisNotFoundError(repo_name)
    return RepositoryAnalysis(**row.get_analysis())


@router.delete("/{repo_name}", status_code=204, summary="Invalidate analysis cache")
async def delete_analysis(repo_name: str, session: DBSession):
    """Delete the persisted analysis for a repository, forcing re-analysis on next run."""
    row = session.exec(
        select(AnalysisResult).where(AnalysisResult.repo_name == repo_name)
    ).first()
    if not row:
        raise AnalysisNotFoundError(repo_name)
    session.delete(row)
    session.commit()
    logger.info("Deleted analysis for '%s'", repo_name)


@router.get("/export/excel", summary="Download Excel report")
async def export_excel(
    session: DBSession,
    export: ExportSvc,
    ranking: RankingSvc,
):
    """Generate and download the full executive Excel report."""
    analyses_raw = [row.get_analysis() for row in session.exec(select(AnalysisResult)).all()]
    if not analyses_raw:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="No analyses found. Run a batch job first.")

    ranked = ranking.rank_projects(analyses_raw)
    path = export.export_excel(ranked)
    return FileResponse(
        path=path,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename="gitgenome_analysis.xlsx",
    )
