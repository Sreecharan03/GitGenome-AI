import logging
from typing import List

from fastapi import APIRouter, Query
from fastapi.responses import FileResponse
from sqlmodel import select

from app.dependencies import DBSession, PortfolioSvc, RankingSvc, ExportSvc
from app.models.analysis import AnalysisResult
from app.schemas.analysis import RepositoryAnalysis
from app.schemas.portfolio import (
    PortfolioSummary,
    RoleResult,
    DomainCount,
    TopProjectsResponse,
    RoleResultsResponse,
    DomainDistributionResponse,
)

logger = logging.getLogger(__name__)
router = APIRouter()


def _all_analyses_raw(session: DBSession, username: str = "") -> list:
    stmt = select(AnalysisResult).order_by(AnalysisResult.updated_at.desc())
    if username:
        stmt = stmt.where(AnalysisResult.github_username == username)
    rows = session.exec(stmt).all()
    seen: set = set()
    result = []
    for row in rows:
        if row.repo_name not in seen:
            seen.add(row.repo_name)
            result.append(row.get_analysis())
    return result


@router.get("/summary", response_model=PortfolioSummary, summary="Portfolio-level statistics")
async def portfolio_summary(
    session: DBSession,
    portfolio: PortfolioSvc,
    username: str = Query(default=""),
):
    raw = _all_analyses_raw(session, username)
    if not raw:
        return PortfolioSummary(
            total_projects=0,
            high_priority_projects=0,
            average_complexity=0.0,
            average_resume_score=0.0,
        )
    result = portfolio.portfolio_summary(raw)
    return PortfolioSummary(**result)


@router.get("/top-projects", response_model=TopProjectsResponse, summary="Top-ranked portfolio projects")
async def top_projects(
    session: DBSession,
    ranking: RankingSvc,
    n: int = Query(default=10, ge=1, le=50),
    username: str = Query(default=""),
):
    raw = _all_analyses_raw(session, username)
    ranked = ranking.top_projects(raw, n=n)
    projects = []
    for r in ranked:
        try:
            projects.append(RepositoryAnalysis(**r))
        except Exception as exc:
            logger.warning("Skipping malformed result: %s", exc)
    return TopProjectsResponse(projects=projects)


@router.get("/roles", response_model=RoleResultsResponse, summary="Best project per target role")
async def best_per_role(
    session: DBSession,
    portfolio: PortfolioSvc,
    username: str = Query(default=""),
):
    raw = _all_analyses_raw(session, username)
    if not raw:
        return RoleResultsResponse(results=[])
    role_map = portfolio.best_project_per_role(raw)
    results = [
        RoleResult(role=role, project_name=data["project_name"], score=data["score"])
        for role, data in role_map.items()
    ]
    return RoleResultsResponse(results=results)


@router.get("/domains", response_model=DomainDistributionResponse, summary="Domain distribution across portfolio")
async def domain_distribution(
    session: DBSession,
    portfolio: PortfolioSvc,
    username: str = Query(default=""),
):
    raw = _all_analyses_raw(session, username)
    dist = portfolio.domain_distribution(raw)
    domains = [DomainCount(domain=d, count=c) for d, c in dist.items()]
    return DomainDistributionResponse(domains=domains)


@router.get("/resume", response_model=TopProjectsResponse, summary="Resume-recommended projects")
async def resume_projects(
    session: DBSession,
    portfolio: PortfolioSvc,
    top_n: int = Query(default=5, ge=1, le=20),
    username: str = Query(default=""),
):
    raw = _all_analyses_raw(session, username)
    recommended = portfolio.recommended_resume_projects(raw, top_n=top_n)
    projects = []
    for r in recommended:
        try:
            projects.append(RepositoryAnalysis(**r))
        except Exception as exc:
            logger.warning("Skipping malformed result: %s", exc)
    return TopProjectsResponse(projects=projects)


@router.get("/export/excel", summary="Download full executive Excel report")
async def export_executive_report(
    session: DBSession,
    portfolio: PortfolioSvc,
    ranking: RankingSvc,
    export: ExportSvc,
    username: str = Query(default=""),
):
    raw = _all_analyses_raw(session, username)
    if not raw:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="No analyses found. Run a batch job first.")

    ranked = ranking.rank_projects(raw)
    summary = portfolio.portfolio_summary(raw)
    role_results = portfolio.best_project_per_role(raw)

    path = export.export_executive_report(
        analyses=ranked,
        portfolio_summary=summary,
        role_results=role_results,
    )
    return FileResponse(
        path=path,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename="gitgenome_executive_report.xlsx",
    )
