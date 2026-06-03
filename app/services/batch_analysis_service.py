import asyncio
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional

from app.core.config import REPOS_DIR, settings
from app.services.analysis_service import RepositoryAnalyzer
from app.services.llm_service import LLMService

logger = logging.getLogger(__name__)


class BatchAnalysisService:

    def __init__(self) -> None:
        self.repo_analyzer = RepositoryAnalyzer()
        self.llm_service = LLMService()
        self.max_workers = settings.MAX_WORKERS

    # ------------------------------------------------------------------
    # Repository discovery
    # ------------------------------------------------------------------

    def get_local_repositories(self, github_username: str = "") -> List[Path]:
        """Return all locally cloned repositories for a user, sorted by name.

        Repos are stored under REPOS_DIR/<github_username>/ when username is
        provided.  Falls back to the flat REPOS_DIR for legacy layout.
        """
        if github_username:
            user_dir = REPOS_DIR / github_username
            if user_dir.is_dir():
                repos = [p for p in user_dir.iterdir() if p.is_dir()]
                repos.sort()
                logger.info("Found %d local repositories for '%s'", len(repos), github_username)
                return repos

        # Legacy: flat REPOS_DIR (skip any user-named subdirectories)
        repos = [p for p in REPOS_DIR.iterdir() if p.is_dir()]
        repos.sort()
        logger.info("Found %d local repositories (flat layout)", len(repos))
        return repos

    @staticmethod
    def list_users() -> List[str]:
        """Return github usernames that have a local repos subdirectory."""
        if not REPOS_DIR.is_dir():
            return []
        return sorted(p.name for p in REPOS_DIR.iterdir() if p.is_dir())

    # ------------------------------------------------------------------
    # Single-repo analysis
    # ------------------------------------------------------------------

    def analyze_repository(
        self,
        repo_path: Path,
        force_reanalyze: bool = False,
    ) -> Dict[str, Any]:
        repo_name = repo_path.name

        if not force_reanalyze:
            cached = self.llm_service.load_cache(repo_name)
            if cached:
                logger.debug("Using cached analysis for '%s'", repo_name)
                return {"repository": repo_name, "status": "cached", "analysis": cached}

        try:
            context = self.repo_analyzer.extract_repository_context(str(repo_path))
            result = self.llm_service.analyze_repository(context, use_cache=False)
            return {"repository": repo_name, "status": "success", "analysis": result}
        except Exception as exc:
            logger.error("Analysis failed for '%s': %s", repo_name, exc)
            return {"repository": repo_name, "status": "failed", "error": str(exc)}

    # ------------------------------------------------------------------
    # Async batch — bounded concurrency via semaphore
    # ------------------------------------------------------------------

    async def _analyze_repository_async(
        self,
        repo_path: Path,
        semaphore: asyncio.Semaphore,
        force_reanalyze: bool,
        progress_callback: Optional[callable] = None,
    ) -> Dict[str, Any]:
        async with semaphore:
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None,
                lambda: self.analyze_repository(repo_path, force_reanalyze),
            )
            if progress_callback:
                progress_callback(result)
            return result

    async def analyze_all_async(
        self,
        force_reanalyze: bool = False,
        progress_callback: Optional[callable] = None,
        github_username: str = "",
    ) -> Dict[str, Any]:
        """Analyze all local repos with bounded concurrency. Non-blocking."""
        repositories = self.get_local_repositories(github_username)
        if not repositories:
            return {
                "total_repositories": 0,
                "successful": 0,
                "cached": 0,
                "failed": 0,
                "results": [],
            }

        semaphore = asyncio.Semaphore(self.max_workers)
        tasks = [
            self._analyze_repository_async(repo, semaphore, force_reanalyze, progress_callback)
            for repo in repositories
        ]
        results = await asyncio.gather(*tasks, return_exceptions=False)

        successful = sum(1 for r in results if r["status"] == "success")
        cached = sum(1 for r in results if r["status"] == "cached")
        failed = sum(1 for r in results if r["status"] == "failed")

        logger.info(
            "Batch complete — total: %d, success: %d, cached: %d, failed: %d",
            len(repositories),
            successful,
            cached,
            failed,
        )

        return {
            "total_repositories": len(repositories),
            "successful": successful,
            "cached": cached,
            "failed": failed,
            "results": list(results),
        }

    # Sync wrapper kept for backward compatibility with existing scripts
    def analyze_all_repositories(self, force_reanalyze: bool = False) -> Dict[str, Any]:
        return asyncio.run(self.analyze_all_async(force_reanalyze=force_reanalyze))
