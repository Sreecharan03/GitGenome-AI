import json
import logging
from pathlib import Path
from typing import List, Optional, Dict, Any

import numpy as np

from app.core.config import FAISS_DIR
from app.schemas.search import SearchResult

logger = logging.getLogger(__name__)


class FAISSService:
    """
    Manages a FAISS flat-IP index for semantic search over repository analyses.

    Index files:
      - faiss/repo_index.faiss     — the raw FAISS index
      - faiss/repo_meta.json       — list of {id, repo_name, analysis_snapshot}
    """

    INDEX_FILE = FAISS_DIR / "repo_index.faiss"
    META_FILE = FAISS_DIR / "repo_meta.json"

    def __init__(self, embedding_service) -> None:
        self.embedding_service = embedding_service
        self._index = None
        self._meta: List[Dict[str, Any]] = []
        self._load()

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------

    def _load(self) -> None:
        """Load index and metadata from disk if they exist."""
        if self.INDEX_FILE.exists() and self.META_FILE.exists():
            try:
                import faiss
                self._index = faiss.read_index(str(self.INDEX_FILE))
                with open(self.META_FILE, "r", encoding="utf-8") as f:
                    self._meta = json.load(f)
                logger.info(
                    "FAISS index loaded — %d vectors", self._index.ntotal
                )
            except Exception as exc:
                logger.warning("Failed to load FAISS index: %s — starting fresh", exc)
                self._index = None
                self._meta = []

    def save(self) -> None:
        """Persist index and metadata to disk."""
        if self._index is None or self._index.ntotal == 0:
            return
        try:
            import faiss
            FAISS_DIR.mkdir(parents=True, exist_ok=True)
            faiss.write_index(self._index, str(self.INDEX_FILE))
            with open(self.META_FILE, "w", encoding="utf-8") as f:
                json.dump(self._meta, f, ensure_ascii=False)
            logger.info("FAISS index saved — %d vectors", self._index.ntotal)
        except Exception as exc:
            logger.error("Failed to save FAISS index: %s", exc)

    # ------------------------------------------------------------------
    # Index management
    # ------------------------------------------------------------------

    def _init_index(self, dim: int):
        import faiss
        # Inner-product index — works correctly with L2-normalised vectors (cosine similarity)
        index = faiss.IndexFlatIP(dim)
        return index

    def _repo_exists(self, repo_name: str) -> bool:
        return any(m["repo_name"] == repo_name for m in self._meta)

    def add_repository(self, repo_name: str, analysis) -> None:
        """Add or update a repository in the FAISS index."""
        document = self.embedding_service.build_document(analysis)
        vector = self.embedding_service.embed(document).astype(np.float32).reshape(1, -1)
        dim = vector.shape[1]

        if self._index is None:
            self._index = self._init_index(dim)

        if self._repo_exists(repo_name):
            # Rebuild is the clean path for updates in a flat index
            self._rebuild_excluding(repo_name)

        self._index.add(vector)
        self._meta.append({
            "id": self._index.ntotal - 1,
            "repo_name": repo_name,
            "executive_summary": analysis.executive_summary,
            "domains": analysis.domains,
            "skills": analysis.skills,
        })
        logger.debug("Indexed repository: %s", repo_name)

    def _rebuild_excluding(self, exclude_repo: str) -> None:
        """Remove a repo by rebuilding the index without it."""
        keep = [m for m in self._meta if m["repo_name"] != exclude_repo]
        if not keep:
            self._index = None
            self._meta = []
            return

        documents = []
        for m in keep:
            # We stored enough fields to rebuild the document
            doc = " ".join([
                m.get("repo_name", ""),
                m.get("executive_summary", ""),
                " ".join(m.get("domains", [])),
                " ".join(m.get("skills", [])),
            ])
            documents.append(doc)

        vectors = self.embedding_service.embed_batch(documents).astype(np.float32)
        import faiss
        new_index = self._init_index(vectors.shape[1])
        new_index.add(vectors)

        # Re-assign sequential IDs
        for i, m in enumerate(keep):
            m["id"] = i

        self._index = new_index
        self._meta = keep

    def rebuild_index(self, all_analyses) -> None:
        """Rebuild the entire index from a list of RepositoryAnalysis objects."""
        if not all_analyses:
            return

        documents = [self.embedding_service.build_document(a) for a in all_analyses]
        vectors = self.embedding_service.embed_batch(documents).astype(np.float32)

        import faiss
        self._index = self._init_index(vectors.shape[1])
        self._index.add(vectors)
        self._meta = [
            {
                "id": i,
                "repo_name": a.project_name,
                "executive_summary": a.executive_summary,
                "domains": a.domains,
                "skills": a.skills,
            }
            for i, a in enumerate(all_analyses)
        ]
        logger.info("FAISS index rebuilt — %d vectors", self._index.ntotal)

    # ------------------------------------------------------------------
    # Search
    # ------------------------------------------------------------------

    def is_ready(self) -> bool:
        return self._index is not None and self._index.ntotal > 0

    def search(self, query: str, top_k: int = 10) -> List[SearchResult]:
        """Return top-k repositories semantically similar to the query."""
        if not self.is_ready():
            return []

        query_vector = self.embedding_service.embed(query).astype(np.float32).reshape(1, -1)
        k = min(top_k, self._index.ntotal)

        scores, indices = self._index.search(query_vector, k)

        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < 0 or idx >= len(self._meta):
                continue
            meta = self._meta[idx]
            results.append(
                SearchResult(
                    repository_name=meta["repo_name"],
                    score=float(score),
                    executive_summary=meta.get("executive_summary", ""),
                    domains=meta.get("domains", []),
                    skills=meta.get("skills", []),
                )
            )
        return results
