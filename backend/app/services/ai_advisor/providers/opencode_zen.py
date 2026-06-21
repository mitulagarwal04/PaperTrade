"""OpenCode Zen LLM provider.

Uses OpenAI-compatible API for DeepSeek models and Anthropic-compatible
API for Claude models on OpenCode Zen. Falls back from a paid model to
a free model if available.
"""
import logging
from typing import Optional

from langchain_anthropic import ChatAnthropic
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_openai import ChatOpenAI

from app.services.ai_advisor.providers.base import LLMProvider

logger = logging.getLogger(__name__)

ZEN_OPENAI_URL = "https://opencode.ai/zen/v1"
ZEN_CHAT_URL = "https://opencode.ai/zen/v1/chat/completions"
ZEN_MESSAGES_URL = "https://opencode.ai/zen/v1/messages"


class OpenCodeZenProvider(LLMProvider):
    name = "opencode_zen"
    primary_model = "deepseek-v4-flash"
    fallback_model = "deepseek-v4-flash-free"

    def __init__(self, api_key: str, priority: int = 10):
        self._api_key = api_key
        self.priority = priority

    def _build_model(self, model_name: str) -> Optional[BaseChatModel]:
        if not self._api_key:
            return None
        free_suffix = "-free"
        is_free = model_name.endswith(free_suffix)

        return ChatOpenAI(
            model=model_name,
            temperature=0.3,
            max_tokens=200,
            timeout=30 if not is_free else 60,
            max_retries=2 if not is_free else 1,
            api_key=self._api_key,
            base_url=ZEN_CHAT_URL,
        )
