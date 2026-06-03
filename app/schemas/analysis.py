from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Literal


class RepositoryAnalysis(BaseModel):
    """Mirrors the exact JSON schema returned by the LLM prompt."""

    project_name: str
    executive_summary: str
    problem_statement: str
    domains: List[str]
    technical_architecture: str
    tech_stack: List[str]
    skills: List[str]
    complexity_score: int = Field(ge=1, le=10)
    complexity_reasoning: str
    business_impact: str
    resume_priority: Literal["High", "Medium", "Low"]
    resume_worthiness_score: int = Field(ge=0, le=100)
    should_appear_on_resume: bool
    reasoning: str = ""
    portfolio_uniqueness_score: int = Field(ge=0, le=100)
    uniqueness_level: Literal["Common", "Moderately Unique", "Highly Unique", "Exceptional"]
    role_scores: Dict[str, int]

    # Enriched post-analysis by RankingService — not from LLM
    overall_score: float = 0.0


class AnalysisResultEnvelope(BaseModel):
    """Wraps a single repo analysis result with metadata."""

    repository: str
    status: Literal["success", "cached", "failed"]
    analysis: Optional[RepositoryAnalysis] = None
    error: Optional[str] = None


class BatchAnalysisRequest(BaseModel):
    github_username: Optional[str] = None
    force_reanalyze: bool = False


class BatchAnalysisSummary(BaseModel):
    total_repositories: int
    successful: int
    cached: int
    failed: int
    results: List[AnalysisResultEnvelope]
