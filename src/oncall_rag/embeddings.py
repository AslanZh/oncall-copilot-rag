"""Embeddings client: turns any text chunk (or user query) into a searchable vector."""
from __future__ import annotations

import time
from abc import ABC, abstractmethod
from typing import Literal, Sequence

from .config import Settings
from .providers import ConfigurationError, make_openai_client

Kind = Literal["document", "query"]


class EmbeddingClient(ABC):
    model: str
    dim: int

    @abstractmethod
    def embed(self, texts: Sequence[str], kind: Kind = "document") -> list[list[float]]:
        """Embed a batch of texts. `kind` lets asymmetric models treat queries differently."""

    def embed_query(self, text: str) -> list[float]:
        return self.embed([text], kind="query")[0]


class OpenAICompatibleEmbeddings(EmbeddingClient):
    """text-embedding-3-* via DIAL or OpenAI. Supports Matryoshka-style dimension reduction."""

    def __init__(self, client, model: str, dim: int, send_dimensions: bool = True,
                 batch_size: int = 64, max_retries: int = 4) -> None:
        self.client = client
        self.model = model
        self.dim = dim
        self.send_dimensions = send_dimensions
        self.batch_size = batch_size
        self.max_retries = max_retries

    def embed(self, texts: Sequence[str], kind: Kind = "document") -> list[list[float]]:
        vectors: list[list[float]] = []
        for start in range(0, len(texts), self.batch_size):
            vectors.extend(self._embed_batch(list(texts[start:start + self.batch_size])))
        return vectors

    def _embed_batch(self, batch: list[str]) -> list[list[float]]:
        kwargs: dict = {"model": self.model, "input": batch}
        if self.send_dimensions:
            kwargs["dimensions"] = self.dim
        for attempt in range(self.max_retries):
            try:
                response = self.client.embeddings.create(**kwargs)
                break
            except Exception:  # network / rate-limit errors: exponential backoff
                if attempt == self.max_retries - 1:
                    raise
                time.sleep(2 ** attempt)
        vectors = [item.embedding for item in sorted(response.data, key=lambda d: d.index)]
        if vectors and len(vectors[0]) != self.dim:
            raise ConfigurationError(
                f"Model '{self.model}' returned {len(vectors[0])}-d vectors but EMBEDDING_DIM={self.dim}. "
                "Fix EMBEDDING_DIM (or enable EMBEDDING_SEND_DIMENSIONS)."
            )
        return vectors


class LocalEmbeddings(EmbeddingClient):
    """Offline embeddings with FastEmbed (ONNX, CPU). No API key needed. Default: bge-small-en-v1.5 (384-d)."""

    def __init__(self, model: str = "BAAI/bge-small-en-v1.5") -> None:
        try:
            from fastembed import TextEmbedding
        except ImportError as exc:  # pragma: no cover - optional dependency
            raise ConfigurationError("Install local embeddings support: pip install -r requirements-local.txt") from exc
        self._model = TextEmbedding(model_name=model)
        self.model = model
        self.dim = len(next(iter(self._model.embed(["dimension probe"]))))

    def embed(self, texts: Sequence[str], kind: Kind = "document") -> list[list[float]]:
        texts = list(texts)
        # bge models are asymmetric: queries get an instruction prefix, passages don't.
        vectors = self._model.query_embed(texts) if kind == "query" else self._model.passage_embed(texts)
        return [v.tolist() for v in vectors]


def get_embedding_client(settings: Settings) -> EmbeddingClient:
    provider = settings.embedding_provider.lower()
    if provider == "local":
        model = settings.embedding_model
        if model.startswith("text-embedding"):  # DIAL/OpenAI default left in .env
            model = "BAAI/bge-small-en-v1.5"
        return LocalEmbeddings(model)
    client = make_openai_client(settings, provider)
    return OpenAICompatibleEmbeddings(
        client,
        model=settings.embedding_model,
        dim=settings.embedding_dim,
        send_dimensions=settings.embedding_send_dimensions,
    )
