from pydantic import BaseModel, Field
from typing import List, Optional, Dict


class RepositoryFetchRequest(BaseModel):
    github_username: str
    include_private: bool = False
    github_token: Optional[str] = None


class RepositoryInfo(BaseModel):
    name: str
    full_name: str
    description: Optional[str] = None
    private: bool = False
    language: Optional[str] = None
    stars: int = 0
    forks: int = 0
    clone_url: str


class RepositoryFetchResponse(BaseModel):
    total_repositories: int
    repositories: List[RepositoryInfo]


class AnalyzeRepositoriesRequest(BaseModel):
    repositories: List[str]


class RoleScores(BaseModel):
    scores: Dict[str, int]


class RepositoryAnalysis(BaseModel):
    repository_name: str

    summary: str

    domain: str

    tech_stack: List[str]

    skills: List[str]

    complexity_score: int

    business_impact: str

    resume_priority: str

    role_scores: Dict[str, int]


class AnalysisResponse(BaseModel):
    total_repositories: int
    analyses: List[RepositoryAnalysis]


class SearchRequest(BaseModel):
    query: str
    top_k: int = Field(default=10)


class SearchResult(BaseModel):
    repository_name: str
    score: float
    summary: str


class SearchResponse(BaseModel):
    results: List[SearchResult]