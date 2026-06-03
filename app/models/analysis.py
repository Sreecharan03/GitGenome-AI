import json
from datetime import datetime
from typing import Optional, Dict, Any

from sqlmodel import SQLModel, Field


class AnalysisResult(SQLModel, table=True):
    """Persisted repository analysis result."""

    __tablename__ = "analysis_results"

    id: Optional[int] = Field(default=None, primary_key=True)
    repo_name: str = Field(index=True)
    github_username: str = Field(default="", index=True)
    cache_version: str = Field(default="v1")

    # Full LLM output stored as JSON text
    analysis_json: str = Field(default="{}")

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    def get_analysis(self) -> Dict[str, Any]:
        return json.loads(self.analysis_json)

    def set_analysis(self, data: Dict[str, Any]) -> None:
        self.analysis_json = json.dumps(data, ensure_ascii=False)
        self.updated_at = datetime.utcnow()
