from pydantic import BaseModel
from typing import Optional, Literal
from datetime import datetime


class JobStatus(BaseModel):
    job_id: str
    status: Literal["pending", "running", "completed", "failed"]
    total: int
    completed: int
    failed: int
    progress_pct: float
    step: str = ""
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    error: Optional[str] = None


class JobResult(BaseModel):
    job_id: str
    status: str
    total_repositories: int
    successful: int
    cached: int
    failed: int
