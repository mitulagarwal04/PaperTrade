"""FX rate service with live USD→INR rate fetching and caching."""
import asyncio
import logging
from datetime import datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP
from typing import Optional

import httpx

from app.utils.api_metrics import track

logger = logging.getLogger(__name__)

FX_CACHE_TTL = 300
FX_FALLBACK_RATE = Decimal("83.0")
FX_API_URL = "https://api.frankfurter.dev/v1/latest"

_fx_cache: dict = {"rate": None, "fetched_at": None, "lock": asyncio.Lock()}


async def get_usd_inr_rate() -> Decimal:
    """Get the latest USD→INR rate.

    Returns cached rate if fresh, otherwise fetches live.
    Falls back to 83.0 if the API is unavailable.
    """
    now = datetime.utcnow()

    if _fx_cache["rate"] is not None and _fx_cache["fetched_at"] is not None:
        age = now - _fx_cache["fetched_at"]
        if age < timedelta(seconds=FX_CACHE_TTL):
            return _fx_cache["rate"]

    async with _fx_cache["lock"]:
        if _fx_cache["rate"] is not None and _fx_cache["fetched_at"] is not None:
            age = now - _fx_cache["fetched_at"]
            if age < timedelta(seconds=FX_CACHE_TTL):
                return _fx_cache["rate"]

        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    FX_API_URL,
                    params={"from": "USD", "to": "INR"},
                    timeout=10.0,
                    follow_redirects=True,
                )
                response.raise_for_status()
                data = response.json()
                rate = Decimal(str(data["rates"]["INR"]))
                _fx_cache["rate"] = rate
                _fx_cache["fetched_at"] = datetime.utcnow()
                logger.info(f"Fetched live USD/INR rate: {rate}")
                track("frankfurter", True)
                return rate
        except Exception as e:
            logger.warning(f"Failed to fetch live FX rate: {e}. Using fallback {FX_FALLBACK_RATE}")
            track("frankfurter", False, error=str(e))
            return FX_FALLBACK_RATE


async def convert_to_inr(amount: Decimal, from_currency: str = "USD") -> Decimal:
    """Convert an amount to INR.

    Args:
        amount: Amount in foreign currency
        from_currency: Source currency code (default USD)

    Returns:
        Amount in INR, rounded to 2 decimal places
    """
    if from_currency.upper() == "INR":
        return amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    rate = await get_usd_inr_rate()
    result = amount * rate
    return result.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
