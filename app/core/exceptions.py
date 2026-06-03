from fastapi import Request
from fastapi.responses import JSONResponse


# ------------------------------------------------------------------
# Domain exceptions
# ------------------------------------------------------------------

class GitGenomeError(Exception):
    """Base exception for all application errors."""


class RepositoryNotFoundError(GitGenomeError):
    def __init__(self, repo_name: str):
        super().__init__(f"Repository not found: {repo_name}")
        self.repo_name = repo_name


class AnalysisNotFoundError(GitGenomeError):
    def __init__(self, repo_name: str):
        super().__init__(f"No analysis found for repository: {repo_name}")
        self.repo_name = repo_name


class JobNotFoundError(GitGenomeError):
    def __init__(self, job_id: str):
        super().__init__(f"Job not found: {job_id}")
        self.job_id = job_id


class GitHubServiceError(GitGenomeError):
    """Wraps GitHub API errors."""


class LLMServiceError(GitGenomeError):
    """Wraps vLLM / inference errors."""


class FAISSNotReadyError(GitGenomeError):
    """Raised when the FAISS index has not been built yet."""
    def __init__(self):
        super().__init__(
            "Semantic search index is not ready. "
            "Run a batch analysis first to build the index."
        )


# ------------------------------------------------------------------
# FastAPI exception handlers
# ------------------------------------------------------------------

async def repository_not_found_handler(
    request: Request,
    exc: RepositoryNotFoundError,
) -> JSONResponse:
    return JSONResponse(
        status_code=404,
        content={"detail": str(exc), "repo_name": exc.repo_name},
    )


async def analysis_not_found_handler(
    request: Request,
    exc: AnalysisNotFoundError,
) -> JSONResponse:
    return JSONResponse(
        status_code=404,
        content={"detail": str(exc), "repo_name": exc.repo_name},
    )


async def job_not_found_handler(
    request: Request,
    exc: JobNotFoundError,
) -> JSONResponse:
    return JSONResponse(
        status_code=404,
        content={"detail": str(exc), "job_id": exc.job_id},
    )


async def faiss_not_ready_handler(
    request: Request,
    exc: FAISSNotReadyError,
) -> JSONResponse:
    return JSONResponse(
        status_code=503,
        content={"detail": str(exc)},
    )


async def github_service_error_handler(
    request: Request,
    exc: GitHubServiceError,
) -> JSONResponse:
    return JSONResponse(
        status_code=502,
        content={"detail": str(exc)},
    )


async def llm_service_error_handler(
    request: Request,
    exc: LLMServiceError,
) -> JSONResponse:
    return JSONResponse(
        status_code=503,
        content={"detail": str(exc)},
    )


def register_exception_handlers(app) -> None:
    """Register all domain exception handlers on the FastAPI app."""
    app.add_exception_handler(RepositoryNotFoundError, repository_not_found_handler)
    app.add_exception_handler(AnalysisNotFoundError, analysis_not_found_handler)
    app.add_exception_handler(JobNotFoundError, job_not_found_handler)
    app.add_exception_handler(FAISSNotReadyError, faiss_not_ready_handler)
    app.add_exception_handler(GitHubServiceError, github_service_error_handler)
    app.add_exception_handler(LLMServiceError, llm_service_error_handler)
