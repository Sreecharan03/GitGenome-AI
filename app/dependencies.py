"""
FastAPI dependency providers.
All services are instantiated once and reused across requests.
"""
from functools import lru_cache
from typing import Annotated

from fastapi import Depends
from sqlmodel import Session

from app.db.session import get_session
from app.services.github_service import GitHubService
from app.services.analysis_service import RepositoryAnalyzer
from app.services.llm_service import LLMService
from app.services.batch_analysis_service import BatchAnalysisService
from app.services.ranking_service import RankingService
from app.services.portfolio_service import PortfolioService
from app.services.export_service import ExportService
from app.services.embedding_service import EmbeddingService
from app.services.faiss_service import FAISSService


# ------------------------------------------------------------------
# Singleton service factories (instantiated once per process)
# ------------------------------------------------------------------

@lru_cache(maxsize=1)
def get_github_service() -> GitHubService:
    return GitHubService()


@lru_cache(maxsize=1)
def get_repo_analyzer() -> RepositoryAnalyzer:
    return RepositoryAnalyzer()


@lru_cache(maxsize=1)
def get_llm_service() -> LLMService:
    return LLMService()


@lru_cache(maxsize=1)
def get_batch_service() -> BatchAnalysisService:
    return BatchAnalysisService()


@lru_cache(maxsize=1)
def get_ranking_service() -> RankingService:
    return RankingService()


@lru_cache(maxsize=1)
def get_portfolio_service() -> PortfolioService:
    return PortfolioService()


@lru_cache(maxsize=1)
def get_export_service() -> ExportService:
    return ExportService()


@lru_cache(maxsize=1)
def get_embedding_service() -> EmbeddingService:
    return EmbeddingService()


@lru_cache(maxsize=1)
def get_faiss_service() -> FAISSService:
    embedding_service = get_embedding_service()
    return FAISSService(embedding_service=embedding_service)


# ------------------------------------------------------------------
# Annotated shortcuts for route signatures
# ------------------------------------------------------------------

DBSession = Annotated[Session, Depends(get_session)]
GithubSvc = Annotated[GitHubService, Depends(get_github_service)]
LLMSvc = Annotated[LLMService, Depends(get_llm_service)]
BatchSvc = Annotated[BatchAnalysisService, Depends(get_batch_service)]
RankingSvc = Annotated[RankingService, Depends(get_ranking_service)]
PortfolioSvc = Annotated[PortfolioService, Depends(get_portfolio_service)]
ExportSvc = Annotated[ExportService, Depends(get_export_service)]
FaissSvc = Annotated[FAISSService, Depends(get_faiss_service)]
