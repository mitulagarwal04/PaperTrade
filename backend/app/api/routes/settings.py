"""Settings API routes — persist and retrieve LLM provider/model selection."""
import logging
from pydantic import BaseModel
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.models.setting import AppSetting
from app.services.ai_advisor.providers.base import PROVIDER_MAP, _register_providers
from app.utils.api_metrics import get_metrics

logger = logging.getLogger(__name__)
router = APIRouter(tags=["settings"])

_register_providers()

AVAILABLE_PROVIDERS = {}
for _name, _cls in PROVIDER_MAP.items():
    AVAILABLE_PROVIDERS[_name] = {
        "primary_model": _cls.primary_model,
        "fallback_model": _cls.fallback_model,
    }


class LlmSettingsBody(BaseModel):
    provider: str
    model: str = ""


@router.get("/settings/llm")
async def get_llm_settings(session: AsyncSession = Depends(get_db)):
    result = await session.execute(
        select(AppSetting).where(AppSetting.key.in_(["llm_provider", "llm_model"]))
    )
    rows = {r.key: r.value for r in result.scalars().all()}
    return {
        "current": {
            "provider": rows.get("llm_provider", "opencode_zen"),
            "model": rows.get("llm_model", "deepseek-v4-flash-free"),
        },
        "available": AVAILABLE_PROVIDERS,
    }


@router.put("/settings/llm")
async def set_llm_settings(
    body: LlmSettingsBody,
    session: AsyncSession = Depends(get_db),
):
    provider = body.provider
    model = body.model

    if provider not in PROVIDER_MAP:
        raise HTTPException(400, f"Unknown provider '{provider}'. Available: {list(PROVIDER_MAP.keys())}")

    result = await session.execute(
        select(AppSetting).where(AppSetting.key.in_(["llm_provider", "llm_model"]))
    )
    existing = {r.key: r for r in result.scalars().all()}

    prov_row = existing.get("llm_provider")
    if prov_row:
        prov_row.value = provider
    else:
        session.add(AppSetting(key="llm_provider", value=provider))

    model_val = model or PROVIDER_MAP[provider].primary_model
    model_row = existing.get("llm_model")
    if model_row:
        model_row.value = model_val
    else:
        session.add(AppSetting(key="llm_model", value=model_val))

    await session.commit()

    _reset_provider_chain()

    return {
        "current": {"provider": provider, "model": model_val},
        "available": AVAILABLE_PROVIDERS,
    }


def _reset_provider_chain():
    import app.services.ai_advisor.providers.base as base_mod
    base_mod._chain_instance = None


@router.get("/settings/api-usage")
async def get_api_usage():
    metrics = get_metrics()
    return {"providers": metrics.get_all()}
