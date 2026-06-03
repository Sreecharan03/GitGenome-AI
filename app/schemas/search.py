from pydantic import BaseModel, Field
from typing import List


class SearchRequest(BaseModel):
    query: str
    top_k: int = Field(default=10, ge=1, le=50)


class SearchResult(BaseModel):
    repository_name: str
    score: float
    executive_summary: str
    domains: List[str]
    skills: List[str]


class SearchResponse(BaseModel):
    query: str
    total_results: int
    results: List[SearchResult]
