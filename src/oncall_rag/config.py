"""Central configuration, loaded from environment variables and an optional `.env` file."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")


def _env(name: str, default: str | None = None) -> str | None:
    value = os.getenv(name)
    return value if value not in (None, "") else default


def _env_bool(name: str, default: bool) -> bool:
    value = _env(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    # --- Generation (LLM) -------------------------------------------------
    llm_provider: str = field(default_factory=lambda: _env("LLM_PROVIDER", "dial"))
    llm_model: str = field(default_factory=lambda: _env("LLM_MODEL", "gpt-4o-mini-2024-07-18"))
    llm_temperature: float = field(default_factory=lambda: float(_env("LLM_TEMPERATURE", "0.1")))
    llm_max_tokens: int = field(default_factory=lambda: int(_env("LLM_MAX_TOKENS", "900")))

    # --- Embeddings -------------------------------------------------------
    embedding_provider: str = field(default_factory=lambda: _env("EMBEDDING_PROVIDER", "dial"))
    embedding_model: str = field(default_factory=lambda: _env("EMBEDDING_MODEL", "text-embedding-3-small-1"))
    embedding_dim: int = field(default_factory=lambda: int(_env("EMBEDDING_DIM", "1536")))
    embedding_send_dimensions: bool = field(
        default_factory=lambda: _env_bool("EMBEDDING_SEND_DIMENSIONS", True)
    )

    # --- Provider credentials --------------------------------------------
    dial_api_key: str | None = field(default_factory=lambda: _env("DIAL_API_KEY"))
    dial_endpoint: str = field(default_factory=lambda: _env("DIAL_ENDPOINT", "https://ai-proxy.lab.epam.com"))
    dial_api_version: str = field(default_factory=lambda: _env("DIAL_API_VERSION", "2024-02-01"))
    openai_api_key: str | None = field(default_factory=lambda: _env("OPENAI_API_KEY"))
    openai_base_url: str | None = field(default_factory=lambda: _env("OPENAI_BASE_URL"))

    # --- Vector database --------------------------------------------------
    database_url: str = field(
        default_factory=lambda: _env("DATABASE_URL", "postgresql://rag:rag@localhost:5433/oncall_rag")
    )

    # --- Retrieval / chunking --------------------------------------------
    top_k: int = field(default_factory=lambda: int(_env("TOP_K", "5")))
    min_score: float = field(default_factory=lambda: float(_env("MIN_SCORE", "0.2")))
    chunk_max_chars: int = field(default_factory=lambda: int(_env("CHUNK_MAX_CHARS", "1200")))
    chunk_overlap_chars: int = field(default_factory=lambda: int(_env("CHUNK_OVERLAP_CHARS", "150")))
    data_dir: Path = field(default_factory=lambda: Path(_env("DATA_DIR", str(PROJECT_ROOT / "data" / "raw"))))


def get_settings() -> Settings:
    return Settings()
