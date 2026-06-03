import json
from datetime import datetime
from typing import Optional, Dict, Any

from sqlmodel import SQLModel, Field


class AnalysisJob(SQLModel, table=True):
    """Tracks the lifecycle of a background batch analysis job."""

    __tablename__ = "analysis_jobs"

    id: str = Field(primary_key=True)          # UUID string
    status: str = Field(default="pending")     # pending | running | completed | failed
    github_username: str = Field(default="")
    force_reanalyze: bool = Field(default=False)

    total: int = Field(default=0)
    completed: int = Field(default=0)
    failed: int = Field(default=0)

    error: Optional[str] = Field(default=None)
    step: str = Field(default="")          # human-readable current step, e.g. "Cloning 12/84…"

    # JSON-serialised list of AnalysisResultEnvelope dicts
    result_json: str = Field(default="[]")

    started_at: Optional[datetime] = Field(default=None)
    completed_at: Optional[datetime] = Field(default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    @property
    def progress_pct(self) -> float:
        if self.total == 0:
            return 0.0
        return round((self.completed + self.failed) / self.total * 100, 1)

    def get_results(self) -> list:
        return json.loads(self.result_json)

    def set_results(self, data: list) -> None:
        self.result_json = json.dumps(data, ensure_ascii=False)
