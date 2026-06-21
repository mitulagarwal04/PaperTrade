import asyncio
from datetime import datetime, timezone
from typing import Optional

from app.providers.base import BaseProvider, ProviderError
from app.providers.schemas import AssetPrice
from app.utils.api_metrics import track


class YFinanceProvider(BaseProvider):
    name = "yfinance"
    priority = 10

    FUTURES_MAP = {
        "GOLD": "GC=F",
        "SILVER": "SI=F",
    }

    @property
    def rate_limit_delay(self) -> float:
        return 1.0

    async def fetch_price(self, symbol: str, exchange: Optional[str] = None) -> AssetPrice:
        try:
            result = await asyncio.get_event_loop().run_in_executor(
                None, self._fetch_sync, symbol, exchange
            )
            track("yfinance", True)
            return result
        except Exception as e:
            err = str(e)
            rl = "rate" in err.lower() or "429" in err
            track("yfinance", False, rate_limited=rl, error=err)
            raise ProviderError(f"yfinance fetch failed for {symbol}: {e}")

    def _fetch_sync(self, symbol: str, exchange: Optional[str] = None) -> AssetPrice:
        import yfinance as yf
        normalized = self._normalize_symbol(symbol, exchange)
        ticker = yf.Ticker(normalized)
        info = ticker.info
        if not info:
            raise ProviderError(f"No data returned for {normalized}")
        price = info.get("currentPrice") or info.get("regularMarketPrice") or info.get("previousClose")
        if price is None:
            raise ProviderError(f"Could not extract price for {normalized}")
        return AssetPrice(
            symbol=symbol.upper(),
            price=float(price),
            currency=info.get("currency", "USD").upper(),
            timestamp=datetime.now(timezone.utc),
            source=self.name,
        )

    async def health_check(self) -> bool:
        try:
            await self.fetch_price("AAPL")
            return True
        except Exception:
            return False

    def _normalize_symbol(self, symbol: str, exchange: Optional[str] = None) -> str:
        symbol = symbol.upper()
        if symbol in self.FUTURES_MAP:
            return self.FUTURES_MAP[symbol]
        if exchange and exchange.upper() == "NSE":
            if not symbol.endswith(".NS"):
                return symbol + ".NS"
            return symbol
        return symbol
