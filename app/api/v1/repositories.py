import logging
from typing import List

from fastapi import APIRouter
from sqlmodel import Session, select

from app.core.config import REPOS_DIR
from app.core.exceptions import GitHubServiceError
from app.dependencies import DBSession, GithubSvc
from app.models.analysis import AnalysisResult
from app.schemas.repository import (
    RepositoryFetchRequest,
    RepositoryFetchResponse,
    CloneRequest,
    CloneResult,
    CloneResponse,
    RepositoryInfo,
)

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/fetch", response_model=RepositoryFetchResponse, summary="Fetch repository list from GitHub")
async def fetch_repositories(
    body: RepositoryFetchRequest,
    github: GithubSvc,
):
    """
    Fetch the list of public (or private, with token) repositories
    for a GitHub user. Does not clone — only returns metadata.
    """
    try:
        return github.get_repositories(
            github_username=body.github_username,
            include_private=body.include_private,
            github_token=body.github_token,
        )
    except Exception as exc:
        logger.error("GitHub fetch failed: %s", exc)
        raise GitHubServiceError(str(exc)) from exc


@router.post("/clone", response_model=CloneResponse, summary="Clone repositories locally")
async def clone_repositories(
    body: CloneRequest,
    github: GithubSvc,
):
    """Clone a list of repositories to local disk."""
    raw_results = github.clone_multiple_repositories(body.repositories, github_username=body.github_username or "")
    results = [CloneResult(**r) for r in raw_results]
    return CloneResponse(total=len(results), results=results)


@router.get("", response_model=List[RepositoryInfo], summary="List locally cloned repositories")
async def list_local_repositories():
    """Return all repositories that have been cloned to local disk."""
    repos = []
    if REPOS_DIR.exists():
        for item in sorted(REPOS_DIR.iterdir()):
            if item.is_dir():
                repos.append(
                    RepositoryInfo(
                        name=item.name,
                        full_name=item.name,
                        clone_url="",
                    )
                )
    return repos
