import logging
from typing import List

import numpy as np

from app.core.config import settings

logger = logging.getLogger(__name__)


class EmbeddingService:
    """
    Thin wrapper around sentence-transformers.
    Loaded lazily so startup never blocks on model download.
    """

    def __init__(self) -> None:
        self.model_name = settings.EMBEDDING_MODEL
        self._model = None

    @property
    def model(self):
        if self._model is None:
            from sentence_transformers import SentenceTransformer
            logger.info("Loading embedding model: %s", self.model_name)
            self._model = SentenceTransformer(self.model_name)
            logger.info("Embedding model ready.")
        return self._model

    def embed(self, text: str) -> np.ndarray:
        """Return a normalised L2 embedding vector for a single text."""
        return self.model.encode(text, normalize_embeddings=True)

    def embed_batch(self, texts: List[str]) -> np.ndarray:
        """Return normalised embedding matrix for a list of texts."""
        return self.model.encode(
            texts,
            normalize_embeddings=True,
            batch_size=32,
            show_progress_bar=False,
        )

    @staticmethod
    def build_document(analysis) -> str:
        """
        Compose the text that represents a repository in the vector index.
        Combines the most semantically rich fields.
        """
        parts = [
            analysis.project_name,
            analysis.executive_summary,
            analysis.problem_statement,
            " ".join(analysis.domains),
            " ".join(analysis.skills),
            " ".join(analysis.tech_stack),
        ]
        return " ".join(p for p in parts if p)
