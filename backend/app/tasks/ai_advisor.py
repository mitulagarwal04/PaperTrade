"""Background AI recommendation computation task."""
import asyncio
import hashlib
import json
import logging
from datetime import datetime, timezone
from sqlalchemy import select

logger = logging.getLogger(__name__)

CYCLE_SECONDS = 300
MAX_CONCURRENT = 3
DAILY_COST_CAP = 5.0
COST_PER_LLM_CALL = 0.003

_rec_hashes: dict[str, str] = {}
_daily_llm_cost: float = 0.0
_last_cost_reset: datetime | None = None


def _rec_hash(rec: dict) -> str:
    return hashlib.md5(json.dumps(rec, sort_keys=True, default=str).encode()).hexdigest()


def _check_cost_cap() -> bool:
    global _daily_llm_cost, _last_cost_reset
    now = datetime.now(timezone.utc)
    if _last_cost_reset is None or (now - _last_cost_reset).total_seconds() > 86400:
        _daily_llm_cost = 0.0
        _last_cost_reset = now
    return _daily_llm_cost < DAILY_COST_CAP


async def compute_all_recommendations(app_state) -> None:
    await asyncio.sleep(30)  # startup delay — let DB init + first price broadcast complete

    from app.database import make_session_factory
    from app.models.asset import Asset
    from app.services.ai_advisor.service import AIAdvisorService

    session_factory = make_session_factory()
    sem = asyncio.Semaphore(MAX_CONCURRENT)
    llm_enabled = _check_cost_cap()

    async def compute_one(symbol: str) -> tuple[str, dict | None]:
        nonlocal llm_enabled
        async with sem:
            try:
                async with session_factory() as session:
                    service = AIAdvisorService(session)
                    rec = await service.get_recommendation(symbol, force_refresh=True)
                    if not llm_enabled:
                        rec.explanation = None
                    rec_dict = {
                        "action": rec.action, "confidence": rec.confidence,
                        "explanation": rec.explanation,
                        "factors": [f.model_dump() for f in rec.factors],
                    }
                    if rec.explanation:
                        _daily_llm_cost += COST_PER_LLM_CALL
                        llm_enabled = _check_cost_cap()
                    h = _rec_hash(rec_dict)
                    prev = _rec_hashes.get(symbol)
                    if h == prev:
                        return symbol, None
                    _rec_hashes[symbol] = h
                    return symbol, rec_dict
            except Exception as e:
                logger.error(f"Recommendation failed for {symbol}: {e}")
                return symbol, None

    while True:
        try:
            async with session_factory() as session:
                result = await session.execute(select(Asset.symbol).where(Asset.is_active == True))
                all_symbols = result.scalars().all()

            logger.info(f"Computing recommendations for {len(all_symbols)} assets (LLM: {llm_enabled})")
            results = await asyncio.gather(*[compute_one(s) for s in all_symbols])
            changed = {sym: data for sym, data in results if data is not None}

            if changed:
                ws_mgr = getattr(app_state, "ws_manager", None)
                if ws_mgr:
                    await ws_mgr.broadcast({"type": "recommendations", "data": changed})
                    logger.info(f"Broadcast {len(changed)} recommendation changes via WS")
        except Exception as e:
            logger.error(f"Recommendation cycle error: {e}")

        await asyncio.sleep(CYCLE_SECONDS)
