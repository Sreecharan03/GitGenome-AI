import logging
from pathlib import Path
from typing import Dict, Any

from app.core.config import settings

logger = logging.getLogger(__name__)


class RepositoryAnalyzer:

    def __init__(self) -> None:
        self.max_files = settings.MAX_FILES_PER_REPO
        self.max_chars = settings.MAX_CONTEXT_CHARS
        self.max_file_size_bytes = settings.MAX_FILE_SIZE_KB * 1024
        self.important_files = set(settings.IMPORTANT_FILES)
        self.supported_extensions = set(settings.SUPPORTED_EXTENSIONS)

    def extract_repository_context(self, repo_path: str) -> Dict[str, Any]:
        path = Path(repo_path)
        context: Dict[str, Any] = {
            "repository_name": path.name,
            "files": [],
        }
        collected_chars = 0
        files_added = 0

        # Pass 1: priority files (README, requirements, Dockerfile, etc.)
        for file_name in self.important_files:
            file_path = path / file_name
            if not file_path.exists():
                continue
            content = self._read_file(file_path)
            if content is None:
                continue
            context["files"].append({
                "file": file_name,
                "content": content[:10_000],
            })
            collected_chars += len(content)
            files_added += 1
            logger.debug("Added priority file: %s", file_name)

        # Pass 2: source files by supported extension
        for ext in self.supported_extensions:
            if collected_chars >= self.max_chars or files_added >= self.max_files:
                break
            for src_file in sorted(path.rglob(f"*{ext}")):
                if collected_chars >= self.max_chars or files_added >= self.max_files:
                    break
                # Skip vendor / dependency directories
                if any(
                    part in src_file.parts
                    for part in ("node_modules", ".venv", "venv", "__pycache__", ".git", "dist", "build")
                ):
                    continue
                # Skip files that are already included as priority files
                if src_file.name in self.important_files:
                    continue
                content = self._read_file(src_file)
                if content is None:
                    continue
                context["files"].append({
                    "file": str(src_file.relative_to(path)),
                    "content": content[:5_000],
                })
                collected_chars += len(content)
                files_added += 1

        logger.info(
            "Extracted context for '%s': %d files, %d chars",
            path.name,
            files_added,
            collected_chars,
        )
        return context

    def _read_file(self, file_path: Path) -> str | None:
        """Return file text, or None if the file is too large or unreadable."""
        try:
            if file_path.stat().st_size > self.max_file_size_bytes:
                logger.debug("Skipping oversized file: %s", file_path)
                return None
            return file_path.read_text(encoding="utf-8", errors="ignore")
        except Exception as exc:
            logger.debug("Could not read %s: %s", file_path, exc)
            return None
