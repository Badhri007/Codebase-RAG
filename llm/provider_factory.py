# ============================================================================
# llm/provider_factory.py
# ============================================================================
"""Factory for creating LLM provider instances."""

import os
from typing import Optional
from config.settings import API_KEY_ENV_VARS, API_BASE_URLS, DEFAULT_MODELS
from .claude_provider import ClaudeProvider
from .openai_provider import OpenAIProvider
from .gemini_provider import GeminiProvider


class ProviderFactory:
    """Factory for creating LLM provider instances."""

    @staticmethod
    def create_provider(provider_name: str,
                       model: Optional[str] = None,
                       api_key: Optional[str] = None):
        """
        Create an LLM provider instance.

        Args:
            provider_name: Provider name ('claude', 'openai', 'gemini', 'qwen', 'deepseek')
            model: Optional model name (uses default if not provided)
            api_key: Optional API key (uses environment variable if not provided)

        Returns:
            LLM provider instance

        Raises:
            ValueError: If provider is not supported or API key is missing
        """
        provider_name = provider_name.lower()

        # Get API key from parameter or environment
        if not api_key:
            env_var = API_KEY_ENV_VARS.get(provider_name)
            if not env_var:
                raise ValueError(f"Unknown provider: {provider_name}")
            api_key = os.getenv(env_var)
            if not api_key:
                raise ValueError(
                    f"API key not found. Set {env_var} in environment or pass api_key parameter"
                )

        # Get model name
        if not model:
            model = DEFAULT_MODELS.get(provider_name, "gpt-4")

        # Create provider instance
        if provider_name == "claude":
            return ClaudeProvider(api_key, model)

        elif provider_name == "gemini":
            return GeminiProvider(api_key, model)

        elif provider_name in ["openai", "qwen", "deepseek"]:
            base_url = API_BASE_URLS.get(provider_name)
            return OpenAIProvider(api_key, model, base_url)

        else:
            raise ValueError(
                f"Unsupported provider: {provider_name}. "
                f"Supported: claude, openai, gemini, qwen, deepseek"
            )

    @staticmethod
    def list_providers() -> list:
        """
        List all supported providers.

        Returns:
            List of provider names
        """
        return ["claude", "openai", "gemini", "qwen", "deepseek"]
