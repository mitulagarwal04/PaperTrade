"""Abstract LLM provider base + fallback chain."""
import logging
from abc import ABC, abstractmethod
from typing import Optional

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

from app.services.ai_advisor.prompts import SYSTEM_PROMPT, build_user_message
from app.utils.api_metrics import track

logger = logging.getLogger(__name__)


class LLMProviderError(Exception):
    pass


class LLMProvider(ABC):
    name: str
    priority: int = 50
    primary_model: str = ""
    fallback_model: str = ""

    @abstractmethod
    def _build_model(self, model_name: str) -> Optional[BaseChatModel]:
        """Create a LangChain chat model for the given model name.
        Return None if the API key is missing."""
        pass

    def _build_chain(self, model_name: str):
        model = self._build_model(model_name)
        if model is None:
            return None
        prompt = ChatPromptTemplate.from_messages([
            ("system", "{system_prompt}"),
            ("human", "{user_message}"),
        ])
        return prompt | model | StrOutputParser()

    async def generate(
        self,
        factors: list[dict],
        action: str,
        confidence: int | None,
        model_override: str = "",
    ) -> str:
        primary = model_override or self.primary_model
        user_msg = build_user_message(factors, action, confidence)
        chain = self._build_chain(primary)
        if chain is None:
            raise LLMProviderError(f"{self.name}: no API key configured")
        try:
            result = await chain.ainvoke({
                "system_prompt": SYSTEM_PROMPT,
                "user_message": user_msg,
            })
            track(self.name, True)
            return result.strip() if result else ""
        except Exception as e:
            logger.warning(f"{self.name} primary model failed: {e}")
            track(self.name, False, error=str(e))
            if not self.fallback_model:
                raise
            chain = self._build_chain(self.fallback_model)
            if chain is None:
                raise
            try:
                result = await chain.ainvoke({
                    "system_prompt": SYSTEM_PROMPT,
                    "user_message": user_msg,
                })
                track(self.name, True)
                return result.strip() if result else ""
            except Exception as e2:
                track(self.name, False, error=str(e2))
                raise


class ProviderChain:
    """Try multiple LLM providers in priority order until one succeeds."""

    def __init__(self):
        self._providers: list[LLMProvider] = []

    def register(self, provider: LLMProvider) -> None:
        self._providers.append(provider)
        self._providers.sort(key=lambda p: p.priority)

    async def generate(self, factors: list[dict], action: str, confidence: int | None) -> str:
        last_error = None
        for p in self._providers:
            try:
                result = await p.generate(factors, action, confidence)
                logger.info(f"LLM explanation from {p.name} ({p.primary_model})")
                return result
            except LLMProviderError as e:
                last_error = e
                logger.warning(f"LLM provider {p.name} skipped: {e}")
                continue
        logger.error(f"All LLM providers failed: {last_error}")
        return ""


_chain_instance: Optional[ProviderChain] = None


PROVIDER_MAP = {}


def _register_providers() -> None:
    """Populate PROVIDER_MAP once on first import."""
    if PROVIDER_MAP:
        return
    from app.services.ai_advisor.providers.opencode_zen import OpenCodeZenProvider
    from app.services.ai_advisor.providers.nvidia_provider import NVIDIAProvider
    from app.services.ai_advisor.providers.deepseek import DeepSeekProvider
    from app.services.ai_advisor.providers.anthropic import AnthropicProvider

    PROVIDER_MAP["opencode_zen"] = OpenCodeZenProvider
    PROVIDER_MAP["nvidia"] = NVIDIAProvider
    PROVIDER_MAP["deepseek"] = DeepSeekProvider
    PROVIDER_MAP["anthropic"] = AnthropicProvider


def _provider_for_key(key: str) -> str | None:
    for name, cls in PROVIDER_MAP.items():
        if name in key.lower():
            return name
    return None


async def _read_db_llm_settings() -> tuple[str, str]:
    """Read user's LLM preference from DB; fall back to env vars."""
    try:
        from app.database import make_session_factory
        from app.models.setting import AppSetting
        sf = make_session_factory()
        async with sf() as session:
            from sqlalchemy import select
            result = await session.execute(
                select(AppSetting).where(AppSetting.key.in_(["llm_provider", "llm_model"]))
            )
            rows = {r.key: r.value for r in result.scalars().all()}
            provider = rows.get("llm_provider", "")
            model = rows.get("llm_model", "")
            if provider:
                return provider, model
    except Exception:
        pass
    from app.config import get_settings
    settings = get_settings()
    return (settings.llm_provider or "").strip().lower(), (settings.llm_model or "").strip()


async def get_provider_chain_async() -> ProviderChain:
    """Build provider chain using DB preferences (falling back to env vars)."""
    global _chain_instance
    if _chain_instance is not None:
        return _chain_instance

    from app.config import get_settings
    settings = get_settings()
    chain = ProviderChain()
    _register_providers()

    key_map = {
        "opencode_zen": settings.opencode_zen_api_key,
        "nvidia": settings.nvidia_api_key,
        "deepseek": settings.deepseek_api_key,
        "anthropic": settings.anthropic_api_key,
    }

    priorities = {
        "opencode_zen": 10,
        "nvidia": 20,
        "deepseek": 30,
        "anthropic": 40,
    }

    selected, model_override = await _read_db_llm_settings()

    if selected:
        cls = PROVIDER_MAP.get(selected)
        if not cls:
            logger.warning(f"Unknown LLM_PROVIDER={selected!r}, falling back to auto")
        else:
            key = key_map.get(selected)
            if not key:
                logger.warning(f"LLM_PROVIDER={selected!r} has no API key configured")
            else:
                provider = cls(api_key=key, priority=10)
                if model_override:
                    provider.primary_model = model_override
                chain.register(provider)
                _chain_instance = chain
                return chain

    for name in ("opencode_zen", "nvidia", "deepseek", "anthropic"):
        key = key_map.get(name)
        if key:
            cls = PROVIDER_MAP[name]
            provider = cls(api_key=key, priority=priorities[name])
            chain.register(provider)

    if not chain._providers:
        logger.warning("No LLM providers configured — explanations disabled")

    _chain_instance = chain
    return chain


def get_provider_chain() -> ProviderChain:
    """Synchronous fallback — builds chain from env vars only (for non-async callers)."""
    global _chain_instance
    if _chain_instance is not None:
        return _chain_instance

    from app.config import get_settings
    settings = get_settings()
    chain = ProviderChain()
    _register_providers()

    key_map = {
        "opencode_zen": settings.opencode_zen_api_key,
        "nvidia": settings.nvidia_api_key,
        "deepseek": settings.deepseek_api_key,
        "anthropic": settings.anthropic_api_key,
    }

    priorities = {
        "opencode_zen": 10,
        "nvidia": 20,
        "deepseek": 30,
        "anthropic": 40,
    }

    selected = (settings.llm_provider or "").strip().lower()
    model_override = (settings.llm_model or "").strip()

    if selected:
        cls = PROVIDER_MAP.get(selected)
        if not cls:
            logger.warning(f"Unknown LLM_PROVIDER={selected!r}, falling back to auto")
        else:
            key = key_map.get(selected)
            if not key:
                logger.warning(f"LLM_PROVIDER={selected!r} has no API key configured")
            else:
                provider = cls(api_key=key, priority=10)
                if model_override:
                    provider.primary_model = model_override
                chain.register(provider)
                _chain_instance = chain
                return chain

    for name in ("opencode_zen", "nvidia", "deepseek", "anthropic"):
        key = key_map.get(name)
        if key:
            cls = PROVIDER_MAP[name]
            provider = cls(api_key=key, priority=priorities[name])
            chain.register(provider)

    if not chain._providers:
        logger.warning("No LLM providers configured — explanations disabled")

    _chain_instance = chain
    return chain


async def generate_explanation(factors: list[dict], action: str, confidence: int | None) -> str:
    chain = await get_provider_chain_async()
    if not chain._providers:
        return ""
    return await chain.generate(factors, action, confidence)
