"""Finnhub market data provider (free tier).

Supports multiple API keys (KeyRing) for rate-limit avoidance.
Free tier: 60 calls/min per key.
"""
import asyncio
import logging
import time
from datetime import datetime, timezone
from typing import Optional

import httpx

from app.providers.base import BaseProvider, ProviderError, RateLimitError
from app.providers.schemas import AssetPrice
from app.utils.keyring import KeyRing
from app.utils.api_metrics import track

logger = logging.getLogger(__name__)

BASE_URL = "https://finnhub.io/api/v1"
KEY_COOLDOWN = 65.0


class FinnhubProvider(BaseProvider):
    name = "finnhub"
    priority = 15

    def __init__(self, key_ring: KeyRing | None = None, api_key: str | None = None):
        if key_ring:
            self._keys = key_ring
        else:
            self._keys = KeyRing.from_env(api_key)
        self._last_call = 0.0

    @property
    def rate_limit_delay(self) -> float:
        return 1.0

    async def _rate_limit(self) -> None:
        elapsed = time.time() - self._last_call
        if elapsed < self.rate_limit_delay:
            await asyncio.sleep(self.rate_limit_delay - elapsed)

    async def _is_crypto(self, symbol: str) -> bool:
        return symbol.endswith("-USD") or symbol.endswith("-USDT") or symbol.endswith("-USDC")

    async def fetch_price(self, symbol: str, exchange: Optional[str] = None) -> AssetPrice:
        if not self._keys.has_keys:
            raise ProviderError("Finnhub API key not configured")
        await self._rate_limit()

        last_error = None
        is_crypto = await self._is_crypto(symbol)

        for attempt in range(max(1, self._keys.key_count)):
            api_key = self._keys.get_key()
            if not api_key:
                break

            url = f"{BASE_URL}/quote"
            if is_crypto:
                pair = symbol.replace("-", "")
                params = {"symbol": f"BINANCE:{pair}", "token": api_key}
            else:
                params = {"symbol": symbol, "token": api_key}

            self._last_call = time.time()

            try:
                async with httpx.AsyncClient() as client:
                    resp = await client.get(url, params=params, timeout=10)
                    resp.raise_for_status()
                    data = resp.json()

                if "error" in data and "rate limit" in str(data.get("error", "")).lower():
                    self._keys.mark_rate_limited(api_key, KEY_COOLDOWN)
                    track("finnhub", False, rate_limited=True, error=str(data.get("error", "")))
                    continue

                self._keys.mark_success(api_key)
                track("finnhub", True)
                price_c = data.get("c")
                if price_c is None or price_c == 0:
                    raise ProviderError(f"No price for {symbol}: {data}")

                return AssetPrice(
                    symbol=symbol.upper(),
                    price=float(price_c),
                    currency="USD",
                    timestamp=datetime.now(timezone.utc),
                    source=self.name,
                )

            except httpx.HTTPStatusError as e:
                if e.response.status_code == 429:
                    self._keys.mark_rate_limited(api_key, KEY_COOLDOWN)
                    track("finnhub", False, rate_limited=True, error=str(e))
                    continue
                last_error = str(e)
                track("finnhub", False, error=last_error)
                continue
            except (httpx.TimeoutException, httpx.NetworkError) as e:
                last_error = str(e)
                track("finnhub", False, error=last_error)
                continue
            except ProviderError:
                raise
            except Exception as e:
                last_error = str(e)
                continue

        raise ProviderError(f"All Finnhub keys failed for {symbol}: {last_error}")

    async def health_check(self) -> bool:
        return self._keys.has_keys
