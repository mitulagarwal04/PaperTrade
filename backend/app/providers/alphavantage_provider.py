"""Alpha Vantage market data provider (free tier).

Supports multiple API keys (KeyRing) for rate-limit avoidance.
Free tier: 5 calls/min, 500 calls/day per key.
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

BASE_URL = "https://www.alphavantage.co/query"
KEY_COOLDOWN = 70.0


class AlphaVantageProvider(BaseProvider):
    name = "alphavantage"
    priority = 15

    def __init__(self, key_ring: KeyRing | None = None, api_key: str | None = None):
        if key_ring:
            self._keys = key_ring
        else:
            self._keys = KeyRing.from_env(api_key)
        self._last_call = 0.0

    @property
    def rate_limit_delay(self) -> float:
        return 12.0

    async def _rate_limit(self) -> None:
        elapsed = time.time() - self._last_call
        if elapsed < self.rate_limit_delay:
            await asyncio.sleep(self.rate_limit_delay - elapsed)

    async def _is_crypto(self, symbol: str) -> bool:
        return symbol.endswith("-USD") or symbol.endswith("-USDT") or symbol.endswith("-USDC")

    async def _symbol_params(self, symbol: str) -> tuple[dict, bool]:
        if await self._is_crypto(symbol):
            base = symbol.split("-")[0]
            return {"function": "CURRENCY_EXCHANGE_RATE", "from_currency": base, "to_currency": "USD"}, True
        return {"function": "GLOBAL_QUOTE", "symbol": symbol}, False

    async def fetch_price(self, symbol: str, exchange: Optional[str] = None) -> AssetPrice:
        if not self._keys.has_keys:
            raise ProviderError("Alpha Vantage API key not configured")
        await self._rate_limit()

        params_base, is_crypto = await self._symbol_params(symbol)
        last_error = None

        for attempt in range(max(1, self._keys.key_count)):
            api_key = self._keys.get_key()
            if not api_key:
                break

            params = {**params_base, "apikey": api_key}
            self._last_call = time.time()

            try:
                async with httpx.AsyncClient() as client:
                    resp = await client.get(BASE_URL, params=params, timeout=15)
                    resp.raise_for_status()
                    data = resp.json()

                if "Note" in data:
                    self._keys.mark_rate_limited(api_key, KEY_COOLDOWN)
                    track("alphavantage", False, rate_limited=True, error="rate limit Note in response")
                    logger.warning(f"Alpha Vantage key rate-limited, trying next key")
                    await asyncio.sleep(1)
                    continue

                self._keys.mark_success(api_key)
                track("alphavantage", True)

                if is_crypto:
                    info = data.get("Realtime Currency Exchange Rate", {})
                    price_str = info.get("5. Exchange Rate", "")
                    if not price_str:
                        raise ProviderError(f"No crypto rate for {symbol}: {data}")
                    price = float(price_str)
                else:
                    quote = data.get("Global Quote", {})
                    price_str = quote.get("05. price", "")
                    if not price_str:
                        raise ProviderError(f"No quote for {symbol}: {data}")
                    price = float(price_str)

                return AssetPrice(
                    symbol=symbol.upper(),
                    price=price,
                    currency="USD",
                    timestamp=datetime.now(timezone.utc),
                    source=self.name,
                )

            except httpx.HTTPStatusError as e:
                if e.response.status_code == 429:
                    self._keys.mark_rate_limited(api_key, KEY_COOLDOWN)
                    track("alphavantage", False, rate_limited=True, error=str(e))
                    continue
                last_error = str(e)
                track("alphavantage", False, error=last_error)
                continue
            except (httpx.TimeoutException, httpx.NetworkError) as e:
                last_error = str(e)
                track("alphavantage", False, error=last_error)
                continue
            except ProviderError:
                raise
            except Exception as e:
                last_error = str(e)
                continue

        raise ProviderError(f"All Alpha Vantage keys failed for {symbol}: {last_error}")

    async def health_check(self) -> bool:
        return self._keys.has_keys
