import json
import logging
from typing import Optional, Dict, Any

from openai import OpenAI, APIConnectionError, APIStatusError
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
    before_sleep_log,
)

from app.core.config import CACHE_DIR, CACHE_VERSION, settings
from app.core.prompts import REPOSITORY_ANALYSIS_PROMPT

logger = logging.getLogger(__name__)

# Retry on transient network / server errors only
_RETRYABLE = (APIConnectionError, APIStatusError)


class LLMService:

    def __init__(self) -> None:
        self.cache_dir = CACHE_DIR / "repo_analysis"
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.model_name = settings.MODEL_NAME
        self._client: Optional[OpenAI] = None

    # ------------------------------------------------------------------
    # Client — lazy, so startup never fails if vLLM is not yet ready
    # ------------------------------------------------------------------

    @property
    def client(self) -> OpenAI:
        if self._client is None:
            self._client = OpenAI(
                base_url=settings.VLLM_BASE_URL,
                api_key=settings.VLLM_API_KEY,
            )
        return self._client

    def check_health(self) -> bool:
        """Verify vLLM is reachable and the configured model is available."""
        try:
            available = [m.id for m in self.client.models.list().data]
            if self.model_name not in available:
                logger.warning(
                    "Model '%s' not in vLLM. Available: %s",
                    self.model_name,
                    available,
                )
                return False
            return True
        except Exception as exc:
            logger.error("vLLM health check failed: %s", exc)
            return False

    # ------------------------------------------------------------------
    # Cache
    # ------------------------------------------------------------------

    def _cache_path(self, repo_name: str) -> object:
        safe = repo_name.replace("/", "_").replace("\\", "_")
        return self.cache_dir / f"{safe}_{CACHE_VERSION}.json"

    def load_cache(self, repo_name: str) -> Optional[Dict[str, Any]]:
        path = self._cache_path(repo_name)
        if not path.exists():
            return None
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            if "project_name" not in data:
                logger.warning("Stale/invalid cache for '%s' — discarding", repo_name)
                return None
            logger.info("Cache hit: %s", repo_name)
            return data
        except Exception as exc:
            logger.warning("Cache read error for '%s': %s", repo_name, exc)
            return None

    def save_cache(self, repo_name: str, data: Dict[str, Any]) -> None:
        path = self._cache_path(repo_name)
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            logger.info("Cache saved: %s", repo_name)
        except Exception as exc:
            logger.error("Cache write error for '%s': %s", repo_name, exc)

    # ------------------------------------------------------------------
    # LLM call — retried automatically on transient errors
    # ------------------------------------------------------------------

    @retry(
        retry=retry_if_exception_type(_RETRYABLE),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        before_sleep=before_sleep_log(logger, logging.WARNING),
        reraise=True,
    )
    def _call_llm(self, prompt: str) -> str:
        response = self.client.chat.completions.create(
            model=self.model_name,
            temperature=0,
            messages=[{"role": "user", "content": prompt}],
        )
        return response.choices[0].message.content

    # ------------------------------------------------------------------
    # Parsing
    # ------------------------------------------------------------------

    @staticmethod
    def _parse_response(content: str) -> Dict[str, Any]:
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            cleaned = content.replace("```json", "").replace("```", "").strip()
            return json.loads(cleaned)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def analyze_repository(
        self,
        context: Dict[str, Any],
        use_cache: bool = True,
    ) -> Dict[str, Any]:
        repo_name = context["repository_name"]

        if use_cache:
            cached = self.load_cache(repo_name)
            if cached:
                return cached

        logger.info("Sending '%s' to LLM (%s)", repo_name, self.model_name)

        prompt = REPOSITORY_ANALYSIS_PROMPT.replace(
            "{repository_context}",
            json.dumps(context, indent=2),
        )

        raw = self._call_llm(prompt)
        result = self._parse_response(raw)

        self.save_cache(repo_name, result)
        return result
