"""Factory for OpenAI-compatible SDK clients (EPAM DIAL, OpenAI, or any OpenAI-compatible server)."""
from __future__ import annotations

from openai import AzureOpenAI, OpenAI

from .config import Settings


class ConfigurationError(RuntimeError):
    """Raised when required settings (API keys, endpoints) are missing."""


def make_openai_client(settings: Settings, provider: str) -> OpenAI:
    provider = provider.lower()
    if provider == "dial":
        if not settings.dial_api_key:
            raise ConfigurationError(
                "DIAL_API_KEY is not set. Copy .env.example to .env and put your DIAL key there "
                "(or switch LLM_PROVIDER / EMBEDDING_PROVIDER)."
            )
        # DIAL exposes an Azure-OpenAI-compatible API: /openai/deployments/{model}/...
        return AzureOpenAI(
            api_key=settings.dial_api_key,
            azure_endpoint=settings.dial_endpoint,
            api_version=settings.dial_api_version,
            max_retries=3,
            timeout=settings.llm_timeout,
        )
    if provider == "openai":
        if not settings.openai_api_key and not settings.openai_base_url:
            raise ConfigurationError("OPENAI_API_KEY is not set.")
        return OpenAI(
            api_key=settings.openai_api_key or "not-needed",  # local servers (Ollama, LM Studio) ignore it
            base_url=settings.openai_base_url,
            max_retries=3,
            timeout=settings.llm_timeout,
        )
    raise ConfigurationError(f"Unknown provider '{provider}'. Use 'dial' or 'openai'.")
