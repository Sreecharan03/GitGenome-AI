from pathlib import Path
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):

    # =========================
    # GitHub
    # =========================
    GITHUB_TOKEN: str = ""

    # =========================
    # Hugging Face / LLM
    # =========================
    HF_TOKEN: str = ""
    MODEL_NAME: str = "Qwen/Qwen2.5-32B-Instruct"
    VLLM_BASE_URL: str = "http://localhost:8001/v1"
    VLLM_API_KEY: str = "dummy"

    # =========================
    # Project Paths
    # =========================
    BASE_PATH: str = "/teamspace/studios/this_studio/github_repo_analyzer"

    # =========================
    # Cache Versioning
    # =========================
    CACHE_VERSION: str = "v1"

    # =========================
    # FastAPI
    # =========================
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    API_TITLE: str = "GitGenome AI — Repository Intelligence Platform"
    API_VERSION: str = "1.0.0"
    DEBUG: bool = False

    # =========================
    # Analysis Limits
    # =========================
    MAX_FILES_PER_REPO: int = 25
    MAX_FILE_SIZE_KB: int = 512
    MAX_CONTEXT_CHARS: int = 100000
    MAX_WORKERS: int = 4

    # =========================
    # Embeddings
    # =========================
    EMBEDDING_MODEL: str = "BAAI/bge-large-en-v1.5"
    TOP_K_RESULTS: int = 10

    # =========================
    # Report
    # =========================
    DEFAULT_EXCEL_NAME: str = "gitgenome_report.xlsx"

    # =========================
    # LLM Retry
    # =========================
    LLM_MAX_RETRIES: int = 3
    LLM_RETRY_WAIT_SECONDS: int = 5

    # =========================
    # Supported File Types
    # =========================
    SUPPORTED_EXTENSIONS: List[str] = [
        ".py",
        ".ipynb",
        ".md",
        ".txt",
        ".yaml",
        ".yml",
        ".json",
        ".js",
        ".ts",
        ".tsx",
        ".jsx",
        ".go",
        ".rs",
        ".java",
    ]

    IMPORTANT_FILES: List[str] = [
        "README.md",
        "requirements.txt",
        "package.json",
        "Dockerfile",
        "docker-compose.yml",
        ".env.example",
        "pyproject.toml",
        "setup.py",
        "go.mod",
        "Cargo.toml",
    ]

    # =========================
    # Role Categories
    # =========================
    TARGET_ROLES: List[str] = [
        "ML Engineer",
        "GenAI Engineer",
        "AI Engineer",
        "Data Scientist",
        "Data Engineer",
        "MLOps Engineer",
        "Computer Vision Engineer",
        "NLP Engineer",
        "Software Engineer",
        "Full Stack Engineer",
        "Cloud Engineer",
        "Research Engineer",
    ]

    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "ignore"  # tolerate legacy / unknown env vars


settings = Settings()

# ---------------------------------------------------------------------------
# Derived path objects — created lazily by callers, not at import time
# ---------------------------------------------------------------------------
BASE_DIR = Path(settings.BASE_PATH)
REPOS_DIR = BASE_DIR / "data" / "repos"
REPORTS_DIR = BASE_DIR / "data" / "reports"
FAISS_DIR = BASE_DIR / "data" / "faiss"
CACHE_DIR = BASE_DIR / "data" / "cache"
DB_PATH = BASE_DIR / "data" / "gitgenome.db"

CACHE_VERSION = settings.CACHE_VERSION


def ensure_dirs() -> None:
    """Call once at application startup — not at import time."""
    for directory in [REPOS_DIR, REPORTS_DIR, FAISS_DIR, CACHE_DIR]:
        directory.mkdir(parents=True, exist_ok=True)
