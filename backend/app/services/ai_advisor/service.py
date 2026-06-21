"""AIAdvisorService \u2014 orchestrates recommendation computation and caching."""
import logging
from datetime import datetime, timezone
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.signal import AIRecommendation
from app.services.ai_advisor.models import RecommendationOutput
from app.services.ai_advisor.engine import compute_recommendation
from app.services.ai_advisor.llm import generate_explanation
from app.cache.advisor_cache import get_cached_rec, set_cached_rec

logger = logging.getLogger(__name__)


async def _fetch_ohlcv(symbol: str, session: AsyncSession, limit: int = 200) -> list[dict]:
    from sqlalchemy import text
    rows = await session.execute(
        text("""SELECT price, timestamp FROM price_cache WHERE symbol = :symbol ORDER BY timestamp DESC LIMIT :limit"""),
        {"symbol": symbol.upper(), "limit": limit},
    )
    results = []
    for row in rows:
        results.append({"close": float(row[0]), "volume": 0})
    results.reverse()
    return results


class AIAdvisorService:
    def __init__(self, db_session: AsyncSession, ohlcv_fetcher=None):
        self.db = db_session
        self._ohlcv_fetcher = ohlcv_fetcher or _fetch_ohlcv

    async def get_recommendation(self, symbol: str, force_refresh: bool = False) -> RecommendationOutput:
        symbol = symbol.upper()
        if not force_refresh:
            cached = get_cached_rec(symbol)
            if cached:
                return RecommendationOutput(**cached)
            db_rec = await self._get_db_rec(symbol)
            if db_rec and self._is_fresh(db_rec, 300):
                output = self._db_to_output(db_rec)
                set_cached_rec(symbol, output.model_dump())
                return output
        ohlcv = await self._ohlcv_fetcher(symbol, self.db)
        rec = await compute_recommendation(symbol, self.db, ohlcv)
        explanation = await generate_explanation(
            factors=[f.model_dump() for f in rec.factors],
            action=rec.action, confidence=rec.confidence,
        )
        if explanation:
            rec.explanation = explanation
        await self._persist(symbol, rec, bool(explanation))
        set_cached_rec(symbol, rec.model_dump())
        return rec

    async def _get_db_rec(self, symbol: str) -> AIRecommendation | None:
        result = await self.db.execute(
            select(AIRecommendation).where(AIRecommendation.symbol == symbol).order_by(desc(AIRecommendation.calculated_at)).limit(1)
        )
        return result.scalar_one_or_none()

    def _is_fresh(self, rec: AIRecommendation, ttl: int) -> bool:
        if rec.calculated_at is None:
            return False
        return (datetime.now(timezone.utc) - rec.calculated_at).total_seconds() < ttl

    def _db_to_output(self, rec: AIRecommendation) -> RecommendationOutput:
        return RecommendationOutput(action=rec.action, confidence=rec.confidence, explanation=rec.explanation, factors=rec.factors or [])

    async def _persist(self, symbol: str, rec: RecommendationOutput, is_llm: bool) -> None:
        self.db.add(AIRecommendation(
            symbol=symbol, action=rec.action, confidence=rec.confidence,
            explanation=rec.explanation, factors=[f.model_dump() for f in rec.factors],
            is_llm_generated=is_llm,
        ))
        await self.db.commit()
