"""NVIDIA NIM LLM provider (OpenAI-compatible API, free tier)."""
import logging
from typing import Optional

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_openai import ChatOpenAI

from app.services.ai_advisor.providers.base import LLMProvider

logger = logging.getLogger(__name__)

NVIDIA_BASE_URL = "https://integrate.api.nvidia.com/v1"
NVIDIA_FREE_MODEL = "nvidia/llama-3.1-nemotron-ultra-253b-v1:free"


class NVIDIAProvider(LLMProvider):
    name = "nvidia"
    primary_model = NVIDIA_FREE_MODEL
    fallback_model = ""

    def __init__(self, api_key: str, priority: int = 20):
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
            base_url=NVIDIA_BASE_URL,
        )
