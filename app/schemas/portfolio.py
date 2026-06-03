from pydantic import BaseModel
from typing import Dict, List

from app.schemas.analysis import RepositoryAnalysis


class PortfolioSummary(BaseModel):
    total_projects: int
    high_priority_projects: int
    average_complexity: float
    average_resume_score: float


class RoleResult(BaseModel):
    role: str
    project_name: str
    score: int


class DomainCount(BaseModel):
    domain: str
    count: int


class TopProjectsResponse(BaseModel):
    projects: List[RepositoryAnalysis]


class RoleResultsResponse(BaseModel):
    results: List[RoleResult]


class DomainDistributionResponse(BaseModel):
    domains: List[DomainCount]
