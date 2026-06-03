from pydantic import BaseModel
from typing import List, Optional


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


class CloneRequest(BaseModel):
    repositories: List[RepositoryInfo]
    github_username: Optional[str] = ""


class CloneResult(BaseModel):
    repository: str
    status: str
    path: Optional[str] = None
    error: Optional[str] = None


class CloneResponse(BaseModel):
    total: int
    results: List[CloneResult]
