import asyncio
import logging
import uuid
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, BackgroundTasks
from pydantic import BaseModel
from sqlmodel import select

from app.dependencies import DBSession
from app.models.analysis import AnalysisResult
from app.models.job import AnalysisJob
from app.schemas.jobs import JobStatus

logger = logging.getLogger(__name__)
router = APIRouter()


class SetupProfileRequest(BaseModel):
    github_username: str
    github_token: str = ""
    force_reanalyze: bool = False


def _run_setup_profile(
    job_id: str,
    github_username: str,
    github_token: str,
    force_reanalyze: bool,
) -> None:
    """Background task: fetch repos → clone → analyze — all in one shot."""
    from sqlmodel import Session
    from app.db.session import engine
    from app.services.github_service import GitHubService
    from app.services.batch_analysis_service import BatchAnalysisService
    from app.services.faiss_service import FAISSService
    from app.services.embedding_service import EmbeddingService
    from app.schemas.analysis import RepositoryAnalysis

    github_svc = GitHubService()
    batch_svc = BatchAnalysisService()
    embedding_svc = EmbeddingService()
    faiss_svc = FAISSService(embedding_service=embedding_svc)

    def set_step(step: str, **fields) -> None:
        with Session(engine) as s:
            job = s.get(AnalysisJob, job_id)
            if not job:
                return
            job.step = step
            for k, v in fields.items():
                setattr(job, k, v)
            s.add(job)
            s.commit()

    try:
        # ── Step 1: Fetch repo list ───────────────────────────────────────
        set_step("Fetching repositories from GitHub…", status="running", started_at=datetime.utcnow())

        fetch_result = github_svc.get_repositories(
            github_username=github_username,
            include_private=bool(github_token),
            github_token=github_token or None,
        )
        repos = fetch_result.repositories
        logger.info("Profile setup: fetched %d repos for '%s'", len(repos), github_username)

        # ── Step 2: Clone repos ───────────────────────────────────────────
        set_step(f"Cloning {len(repos)} repositories…", total=len(repos))

        cloned = 0
        for repo in repos:
            try:
                github_svc.clone_repository(
                    clone_url=repo.clone_url,
                    repo_name=repo.name,
                    github_username=github_username,
                )
                cloned += 1
                if cloned % 5 == 0 or cloned == len(repos):
                    set_step(f"Cloning repositories ({cloned}/{len(repos)})…")
            except Exception as e:
                logger.warning("Clone failed for '%s': %s", repo.name, e)

        logger.info("Profile setup: cloned %d/%d repos for '%s'", cloned, len(repos), github_username)

        # ── Step 3: Analyze ───────────────────────────────────────────────
        set_step(f"Starting analysis of {cloned} repositories…")

        def on_progress(result: dict) -> None:
            with Session(engine) as s:
                j = s.get(AnalysisJob, job_id)
                if not j:
                    return
                if result["status"] in ("success", "cached"):
                    j.completed += 1
                    analysis_data = result.get("analysis", {})
                    if analysis_data:
                        existing = s.exec(
                            select(AnalysisResult).where(
                                AnalysisResult.repo_name == result["repository"],
                                AnalysisResult.github_username == github_username,
                            )
                        ).first()
                        if existing:
                            existing.set_analysis(analysis_data)
                            s.add(existing)
                        else:
                            ar = AnalysisResult(
                                repo_name=result["repository"],
                                github_username=github_username,
                            )
                            ar.set_analysis(analysis_data)
                            s.add(ar)
                        try:
                            parsed = RepositoryAnalysis(**analysis_data)
                            faiss_svc.add_repository(result["repository"], parsed)
                        except Exception as e:
                            logger.warning("FAISS index failed for '%s': %s", result["repository"], e)
                else:
                    j.failed += 1
                j.step = f"Analyzing repositories ({j.completed + j.failed}/{j.total})…"
                s.add(j)
                s.commit()

        summary = asyncio.run(
            batch_svc.analyze_all_async(
                force_reanalyze=force_reanalyze,
                progress_callback=on_progress,
                github_username=github_username,
            )
        )
        faiss_svc.save()

        with Session(engine) as s:
            job = s.get(AnalysisJob, job_id)
            if job:
                job.status = "completed"
                job.step = f"Done — {summary['successful'] + summary['cached']} repos analyzed"
                job.total = summary["total_repositories"]
                job.completed = summary["successful"] + summary["cached"]
                job.failed = summary["failed"]
                job.completed_at = datetime.utcnow()
                job.set_results(summary["results"])
                s.add(job)
                s.commit()

    except Exception as exc:
        logger.exception("Profile setup job %s failed: %s", job_id, exc)
        with Session(engine) as s:
            job = s.get(AnalysisJob, job_id)
            if job:
                job.status = "failed"
                job.step = ""
                job.error = str(exc)
                job.completed_at = datetime.utcnow()
                s.add(job)
                s.commit()


@router.post("/setup", response_model=JobStatus, status_code=202, summary="Add a GitHub profile: fetch + clone + analyze")
async def setup_profile(
    body: SetupProfileRequest,
    background_tasks: BackgroundTasks,
    session: DBSession,
):
    """
    One-shot endpoint: fetches the user's repos from GitHub, clones them,
    and starts the LLM analysis — all in a single background job.
    Returns a job_id for polling via GET /jobs/{job_id}.
    """
    job_id = str(uuid.uuid4())
    job = AnalysisJob(
        id=job_id,
        status="pending",
        step="Queued",
        github_username=body.github_username,
        force_reanalyze=body.force_reanalyze,
        total=0,
        completed=0,
        failed=0,
    )
    session.add(job)
    session.commit()

    background_tasks.add_task(
        _run_setup_profile,
        job_id=job_id,
        github_username=body.github_username,
        github_token=body.github_token,
        force_reanalyze=body.force_reanalyze,
    )

    logger.info("Profile setup job %s queued for '%s'", job_id, body.github_username)

    return JobStatus(
        job_id=job_id,
        status="pending",
        total=0,
        completed=0,
        failed=0,
        progress_pct=0.0,
        step="Queued",
    )
