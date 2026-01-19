
# ============================================================================
# llm/base_provider.py
# ============================================================================
"""Base class for all LLM providers."""

from abc import ABC, abstractmethod
from typing import List, Dict


class BaseLLMProvider(ABC):
    """Abstract base class for LLM providers."""

    def __init__(self, api_key: str, model: str):
        """
        Initialize LLM provider.

        Args:
            api_key: API key for the provider
            model: Model name to use
        """
        self.api_key = api_key
        self.model = model

    @abstractmethod
    def chat(self, messages: List[Dict[str, str]],
             temperature: float = 0.1,
             max_tokens: int = 4096) -> str:
        """
        Send chat request to LLM.

        Args:
            messages: List of message dictionaries with 'role' and 'content'
            temperature: Sampling temperature
            max_tokens: Maximum tokens in response

        Returns:
            Response text from LLM
        """
        pass

    @abstractmethod
    def validate_api_key(self) -> bool:
        """
        Validate that API key is set and valid.

        Returns:
            True if valid, False otherwise
        """
        pass
