import logging
import uuid
from datetime import datetime

from fastapi import APIRouter, BackgroundTasks
from sqlmodel import select

from app.core.exceptions import JobNotFoundError
from app.dependencies import DBSession, BatchSvc, FaissSvc
from app.models.job import AnalysisJob
from app.models.analysis import AnalysisResult
from app.schemas.analysis import BatchAnalysisRequest
from app.schemas.jobs import JobStatus, JobResult

logger = logging.getLogger(__name__)
router = APIRouter()


def _run_batch_job(
    job_id: str,
    force_reanalyze: bool,
    github_username: str,
) -> None:
    """
    Background task — runs outside the request/response cycle.
    Opens its own DB session to avoid sharing the request session.
    """
    from sqlmodel import Session
    from app.db.session import engine
    from app.services.batch_analysis_service import BatchAnalysisService
    from app.services.faiss_service import FAISSService
    from app.services.embedding_service import EmbeddingService

    batch_svc = BatchAnalysisService()
    embedding_svc = EmbeddingService()
    faiss_svc = FAISSService(embedding_service=embedding_svc)

    with Session(engine) as session:
        job = session.get(AnalysisJob, job_id)
        if not job:
            logger.error("Job %s not found when background task started", job_id)
            return

        job.status = "running"
        job.started_at = datetime.utcnow()
        session.add(job)
        session.commit()

    import asyncio

    completed_results = []

    def on_progress(result: dict) -> None:
        completed_results.append(result)
        with Session(engine) as s:
            j = s.get(AnalysisJob, job_id)
            if not j:
                return
            if result["status"] in ("success", "cached"):
                j.completed += 1
                # Persist to analysis_results table
                analysis_data = result.get("analysis", {})
                if analysis_data:
                    # Upsert — update existing row for this user instead of inserting a duplicate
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
                    # Index into FAISS
                    try:
                        from app.schemas.analysis import RepositoryAnalysis
                        parsed = RepositoryAnalysis(**analysis_data)
                        faiss_svc.add_repository(result["repository"], parsed)
                    except Exception as e:
                        logger.warning("FAISS index failed for %s: %s", result["repository"], e)
            else:
                j.failed += 1
            s.add(j)
            s.commit()

    try:
        summary = asyncio.run(
            batch_svc.analyze_all_async(
                force_reanalyze=force_reanalyze,
                progress_callback=on_progress,
                github_username=github_username,
            )
        )
        faiss_svc.save()

        with Session(engine) as session:
            job = session.get(AnalysisJob, job_id)
            if job:
                job.status = "completed"
                job.total = summary["total_repositories"]
                job.completed = summary["successful"] + summary["cached"]
                job.failed = summary["failed"]
                job.completed_at = datetime.utcnow()
                job.set_results(summary["results"])
                session.add(job)
                session.commit()

    except Exception as exc:
        logger.exception("Batch job %s failed: %s", job_id, exc)
        with Session(engine) as session:
            job = session.get(AnalysisJob, job_id)
            if job:
                job.status = "failed"
                job.error = str(exc)
                job.completed_at = datetime.utcnow()
                session.add(job)
                session.commit()


@router.post("/start", response_model=JobStatus, status_code=202, summary="Start a batch analysis job")
async def start_analysis_job(
    body: BatchAnalysisRequest,
    background_tasks: BackgroundTasks,
    session: DBSession,
    batch_svc: BatchSvc,
):
    """
    Trigger a batch analysis of all locally cloned repositories.
    Returns immediately with a job_id. Poll /jobs/{job_id} for progress.
    """
    repos = batch_svc.get_local_repositories()
    job_id = str(uuid.uuid4())

    job = AnalysisJob(
        id=job_id,
        status="pending",
        github_username=body.github_username or "",
        force_reanalyze=body.force_reanalyze,
        total=len(repos),
        completed=0,
        failed=0,
    )
    session.add(job)
    session.commit()

    background_tasks.add_task(
        _run_batch_job,
        job_id=job_id,
        force_reanalyze=body.force_reanalyze,
        github_username=body.github_username or "",
    )

    logger.info("Batch job %s queued — %d repos", job_id, len(repos))

    return JobStatus(
        job_id=job_id,
        status="pending",
        total=len(repos),
        completed=0,
        failed=0,
        progress_pct=0.0,
        step="Queued",
    )


@router.get("/{job_id}", response_model=JobStatus, summary="Poll job status")
async def get_job_status(job_id: str, session: DBSession):
    """Return current status and progress for a batch analysis job."""
    job = session.get(AnalysisJob, job_id)
    if not job:
        raise JobNotFoundError(job_id)
    return JobStatus(
        job_id=job.id,
        status=job.status,
        total=job.total,
        completed=job.completed,
        failed=job.failed,
        progress_pct=job.progress_pct,
        step=job.step or "",
        started_at=job.started_at,
        completed_at=job.completed_at,
        error=job.error,
    )


@router.get("", response_model=list, summary="List all jobs")
async def list_jobs(session: DBSession):
    """Return all analysis jobs, most recent first."""
    jobs = session.exec(
        select(AnalysisJob).order_by(AnalysisJob.created_at.desc())
    ).all()
    return [
        JobStatus(
            job_id=j.id,
            status=j.status,
            total=j.total,
            completed=j.completed,
            failed=j.failed,
            progress_pct=j.progress_pct,
            step=j.step or "",
            started_at=j.started_at,
            completed_at=j.completed_at,
            error=j.error,
        )
        for j in jobs
    ]
