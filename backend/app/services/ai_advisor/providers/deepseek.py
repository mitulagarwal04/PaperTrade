"""DeepSeek LLM provider (OpenAI-compatible API)."""
import logging
from typing import Optional

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_openai import ChatOpenAI

from app.services.ai_advisor.providers.base import LLMProvider

logger = logging.getLogger(__name__)

DEEPSEEK_BASE_URL = "https://api.deepseek.com/v1"


class DeepSeekProvider(LLMProvider):
    name = "deepseek"
    primary_model = "deepseek-chat"
    fallback_model = "deepseek-reasoner"

    def __init__(self, api_key: str, priority: int = 30):
        self._api_key = api_key
        self.priority = priority

    def _build_model(self, model_name: str) -> Optional[BaseChatModel]:
        if not self._api_key:
            return None
        return ChatOpenAI(
            model=model_name,
            temperature=0.3,
            max_tokens=200,
            timeout=30,
            max_retries=2,
            api_key=self._api_key,
            base_url=DEEPSEEK_BASE_URL,
        )
