"""Anthropic Claude LLM provider."""
import logging
from typing import Optional

from langchain_anthropic import ChatAnthropic
from langchain_core.language_models.chat_models import BaseChatModel

from app.services.ai_advisor.providers.base import LLMProvider

logger = logging.getLogger(__name__)


class AnthropicProvider(LLMProvider):
    name = "anthropic"
    primary_model = "claude-sonnet-4-6"
    fallback_model = "claude-haiku-4-5"

    def __init__(self, api_key: str, priority: int = 40):
        self._api_key = api_key
        self.priority = priority

    def _build_model(self, model_name: str) -> Optional[BaseChatModel]:
        if not self._api_key:
            return None
        timeout = 15 if "haiku" in model_name else 30
        max_retries = 2 if "haiku" in model_name else 3
        return ChatAnthropic(
            model=model_name,
            temperature=0.3,
            max_tokens=200,
            timeout=timeout,
            max_retries=max_retries,
            api_key=self._api_key,
        )
