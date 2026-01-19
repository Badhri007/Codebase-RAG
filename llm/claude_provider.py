# ============================================================================
# llm/claude_provider.py
# ============================================================================
"""Anthropic Claude provider implementation."""

from typing import List, Dict
from anthropic import Anthropic
from .base_provider import BaseLLMProvider


class ClaudeProvider(BaseLLMProvider):
    """Claude/Anthropic LLM provider."""

    def __init__(self, api_key: str, model: str = "claude-sonnet-4-20250514"):
        """
        Initialize Claude provider.

        Args:
            api_key: Anthropic API key
            model: Claude model name
        """
        super().__init__(api_key, model)
        self.client = Anthropic(api_key=api_key)

    def chat(self, messages: List[Dict[str, str]],
             temperature: float = 0.1,
             max_tokens: int = 4096) -> str:
        """
        Send chat request to Claude.

        Args:
            messages: List of messages with 'role' and 'content'
            temperature: Sampling temperature
            max_tokens: Maximum tokens in response

        Returns:
            Response text from Claude
        """
        response = self.client.messages.create(
            model=self.model,
            max_tokens=max_tokens,
            temperature=temperature,
            messages=messages
        )

        return response.content[0].text

    def validate_api_key(self) -> bool:
        """Validate Anthropic API key."""
        return bool(self.api_key and self.api_key.startswith('sk-ant-'))
