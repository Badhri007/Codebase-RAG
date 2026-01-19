
# ============================================================================
# llm/gemini_provider.py
# ============================================================================
"""Google Gemini provider implementation."""

from typing import List, Dict
import google.generativeai as genai
from .base_provider import BaseLLMProvider


class GeminiProvider(BaseLLMProvider):
    """Google Gemini LLM provider."""

    def __init__(self, api_key: str, model: str = "gemini-2.0-flash-exp"):
        """
        Initialize Gemini provider.

        Args:
            api_key: Google API key
            model: Gemini model name
        """
        super().__init__(api_key, model)
        genai.configure(api_key=api_key)
        self.client = genai.GenerativeModel(model)

    def chat(self, messages: List[Dict[str, str]],
             temperature: float = 0.1,
             max_tokens: int = 4096) -> str:
        """
        Send chat request to Gemini.

        Args:
            messages: List of messages with 'role' and 'content'
            temperature: Sampling temperature (note: Gemini uses different scale)
            max_tokens: Maximum tokens in response

        Returns:
            Response text from Gemini
        """
        # Convert messages to Gemini format
        history = []
        for msg in messages[:-1]:  # All but last message
            role = "user" if msg["role"] == "user" else "model"
            history.append({
                "role": role,
                "parts": [msg["content"]]
            })

        # Start chat with history
        chat = self.client.start_chat(history=history)

        # Send last message
        response = chat.send_message(messages[-1]["content"])

        return response.text

    def validate_api_key(self) -> bool:
        """Validate Google API key."""
        return bool(self.api_key)
