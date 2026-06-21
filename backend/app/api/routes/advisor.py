"""AI Advisor API endpoint."""
import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_db
from app.models.asset import Asset
from app.services.ai_advisor.service import AIAdvisorService

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/advisor/{symbol}/recommendation")
async def get_recommendation(
    symbol: str, force_refresh: bool = False, session: AsyncSession = Depends(get_db),
):
    symbol = symbol.upper()
    result = await session.execute(select(Asset).where(Asset.symbol == symbol, Asset.is_active == True))
    if result.scalar_one_or_none() is None:
        raise HTTPException(status_code=404, detail=f"Asset '{symbol}' not found")
    service = AIAdvisorService(session)
    rec = await service.get_recommendation(symbol, force_refresh=force_refresh)
    return {
        "symbol": symbol, "action": rec.action, "confidence": rec.confidence,
        "explanation": rec.explanation, "factors": [f.model_dump() for f in rec.factors],
        "is_llm_generated": bool(rec.explanation),
    }
