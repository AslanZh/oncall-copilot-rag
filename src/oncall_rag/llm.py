"""LLM client for chat completions via EPAM DIAL (Azure-OpenAI-compatible) or OpenAI."""
from __future__ import annotations

from typing import Iterator

from .config import Settings
from .providers import make_openai_client

Message = dict[str, str]


class LLMClient:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.model = settings.llm_model
        self.client = make_openai_client(settings, settings.llm_provider)

    def complete(self, messages: list[Message], temperature: float | None = None,
                 max_tokens: int | None = None) -> str:
        """Simple request -> response."""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=self.settings.llm_temperature if temperature is None else temperature,
            max_tokens=max_tokens or self.settings.llm_max_tokens,
        )
        return response.choices[0].message.content or ""

    def stream(self, messages: list[Message], temperature: float | None = None,
               max_tokens: int | None = None) -> Iterator[str]:
        """Streaming request -> yields text deltas as they arrive."""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=self.settings.llm_temperature if temperature is None else temperature,
            max_tokens=max_tokens or self.settings.llm_max_tokens,
            stream=True,
        )
        for chunk in response:
            if chunk.choices and chunk.choices[0].delta and chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content

    def ask(self, prompt: str) -> str:
        return self.complete([{"role": "user", "content": prompt}])
