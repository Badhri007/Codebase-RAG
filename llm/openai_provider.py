
# ============================================================================
# llm/openai_provider.py
# ============================================================================
"""OpenAI and OpenAI-compatible provider implementation."""

from typing import List, Dict, Optional
from openai import OpenAI
from .base_provider import BaseLLMProvider


class OpenAIProvider(BaseLLMProvider):
    """
    OpenAI and OpenAI-compatible provider.
    Works with OpenAI, Qwen, DeepSeek, and other compatible APIs.
    """

    def __init__(self, api_key: str, model: str = "gpt-4o",
                 base_url: Optional[str] = None):
        """
        Initialize OpenAI-compatible provider.

        Args:
            api_key: API key
            model: Model name
            base_url: Optional base URL for compatible APIs (e.g., Qwen, DeepSeek)
        """
        super().__init__(api_key, model)
        self.base_url = base_url
        self.client = OpenAI(api_key=api_key, base_url=base_url)

    def chat(self, messages: List[Dict[str, str]],
             temperature: float = 0.1,
             max_tokens: int = 4096) -> str:
        """
        Send chat request to OpenAI-compatible API.

        Args:
            messages: List of messages with 'role' and 'content'
            temperature: Sampling temperature
            max_tokens: Maximum tokens in response

        Returns:
            Response text from API
        """
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens
        )

        return response.choices[0].message.content

    def validate_api_key(self) -> bool:
        """Validate API key is set."""
        return bool(self.api_key)
