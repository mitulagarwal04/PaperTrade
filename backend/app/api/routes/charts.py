"""Chart data endpoints."""
import asyncio
import logging
import time
from typing import Any

import httpx
import yfinance as yf
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from yfinance.exceptions import YFRateLimitError

from app.api.deps import get_db
from app.models.asset import Asset
from app.services.fx_service import get_usd_inr_rate
from app.utils.api_metrics import track

logger = logging.getLogger(__name__)

router = APIRouter()

INTERVAL_MAP: dict[str, dict[str, str]] = {
    "1d": {"period": "1d", "interval": "5m"},
    "5d": {"period": "5d", "interval": "15m"},
    "1mo": {"period": "1mo", "interval": "1h"},
    "3mo": {"period": "3mo", "interval": "1d"},
    "6mo": {"period": "6mo", "interval": "1d"},
    "1y": {"period": "1y", "interval": "1d"},
    "5y": {"period": "5y", "interval": "1wk"},
}

FALLBACK_INTERVALS: dict[str, list[str]] = {
    "5m": ["5m", "1h", "1d"],
    "15m": ["15m", "1h", "1d"],
    "30m": ["30m", "1h", "1d"],
    "1h": ["1h", "1d"],
    "1d": ["1d"],
    "1wk": ["1wk", "1d"],
}

VALID_RANGES = r"^(1d|5d|1mo|3mo|6mo|1y|5y)$"
VALID_INTERVALS = r"^(1m|5m|15m|30m|1h|1d|1wk)$"

# In-memory cache for chart data
_chart_cache: dict[str, dict[str, Any]] = {}

CRYPTO_SYMBOLS = {"BTC-USD", "ETH-USD", "DOT-USD", "SOL-USD", "ADA-USD", "XRP-USD", "DOGE-USD", "LINK-USD", "MATIC-USD", "AVAX-USD", "UNI-USD", "ATOM-USD", "LTC-USD", "BCH-USD"}

BINANCE_INTERVAL_MAP = {
    "5m": "5m",
    "15m": "15m",
    "30m": "30m",
    "1h": "1h",
    "1d": "1d",
    "1wk": "1w",
}

BINANCE_LIMIT_MAP = {
    "1d": 288,
    "5d": 480,
    "1mo": 720,
    "3mo": 90,
    "6mo": 180,
    "1y": 365,
    "5y": 260,
}


def _get_cache_ttl(interval: str) -> int:
    if interval in ("5m", "15m", "30m"):
        return 60
    elif interval == "1h":
        return 300
    return 600


def _symbol_to_binance(symbol: str) -> str | None:
    """Convert DOT-USD to DOTUSDT, BTC-USD to BTCUSDT, etc."""
    base = symbol.removesuffix("-USD").removesuffix("-USDC")
    if not base:
        return None
    return f"{base}USDT"


async def _fetch_candles_binance(symbol: str, interval: str, period: str) -> list[dict]:
    """Fetch OHLC candles from Binance public API (no key needed)."""
    pair = _symbol_to_binance(symbol)
    if pair is None:
        return []

    binance_interval = BINANCE_INTERVAL_MAP.get(interval)
    limit = BINANCE_LIMIT_MAP.get(period, 100)
    if binance_interval is None:
        return []

    url = "https://api.binance.com/api/v3/klines"
    params = {"symbol": pair, "interval": binance_interval, "limit": limit}

    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(url, params=params, timeout=10)
            resp.raise_for_status()
            raw = resp.json()

            candles = []
        for k in raw:
            candles.append({
                "time": int(k[0]) // 1000,
                "open": float(k[1]),
                "high": float(k[2]),
                "low": float(k[3]),
                "close": float(k[4]),
                "volume": float(k[5]),
            })
        track("binance", True)
        return candles
    except Exception as e:
        logger.warning(f"Binance fetch failed for {pair}: {e}")
        track("binance", False, error=str(e))
        return []


async def _fetch_candles(symbol: str, interval: str, period: str) -> list[dict]:
    """Fetch OHLC candles from yfinance, trying fallback intervals if needed."""
    fallbacks = FALLBACK_INTERVALS.get(interval, [interval])
    last_error = None

    for attempt_interval in fallbacks:
        try:
            loop = asyncio.get_event_loop()
            df = await loop.run_in_executor(
                None,
                lambda: yf.Ticker(symbol).history(
                    period=period,
                    interval=attempt_interval,
                    auto_adjust=True,
                ),
            )

            if df.empty:
                logger.info(f"No data for {symbol} at {attempt_interval}, trying next fallback")
                continue

            candles = []
            for idx, row in df.iterrows():
                candles.append({
                    "time": int(idx.timestamp()),
                    "open": float(row["Open"]),
                    "high": float(row["High"]),
                    "low": float(row["Low"]),
                    "close": float(row["Close"]),
                    "volume": int(row["Volume"]),
                })

            track("yfinance", True)
            return candles
        except YFRateLimitError:
            last_error = "rate_limited"
            logger.warning(f"Rate limited fetching {symbol} at {attempt_interval}")
            track("yfinance", False, rate_limited=True, error="rate_limited")
            await asyncio.sleep(2)
            continue
        except Exception as e:
            last_error = str(e)
            logger.warning(f"Failed to fetch {symbol} at {attempt_interval}: {e}")
            track("yfinance", False, error=str(e))
            continue

    logger.info(f"yfinance failed for {symbol}, trying Binance fallback")
    return await _fetch_candles_binance(symbol, interval, period)


@router.get("/charts/{symbol}")
async def get_chart_data(
    symbol: str,
    range: str = Query("1mo", alias="range", pattern=VALID_RANGES),
    interval: str = Query(None, alias="interval", pattern=VALID_INTERVALS),
    session: AsyncSession = Depends(get_db),
) -> dict:
    """Get historical OHLC chart data for an asset.

    Uses yfinance Ticker.history() with automatic fallback to coarser intervals
    (e.g., 5m → 1h → 1d) when fine-grain data is unavailable (e.g., market closed).
    Results are cached in-memory with per-resolution TTL.
    """
    symbol = symbol.upper().removesuffix(".NS")

    result = await session.execute(
        select(Asset).where(Asset.symbol == symbol, Asset.is_active == True)
    )
    asset = result.scalar_one_or_none()
    if asset is None:
        raise HTTPException(status_code=404, detail="Asset not found or inactive")

    if interval is None:
        interval = INTERVAL_MAP[range]["interval"]

    period = INTERVAL_MAP[range]["period"]
    cache_key = f"chart:{symbol}:{range}:{interval}"
    cache_ttl = _get_cache_ttl(interval)

    now = time.time()
    cached = _chart_cache.get(cache_key)
    if cached and (now - cached["timestamp"]) < cache_ttl:
        return cached["data"]

    yf_symbol = symbol + ".NS" if asset.exchange == "NSE" else symbol
    candles = await _fetch_candles(yf_symbol, interval, period)

    if not candles:
        if cached:
            logger.warning(f"All fetch attempts failed for {symbol}, returning stale cache")
            return cached["data"]
        raise HTTPException(
            status_code=503,
            detail=f"Chart data temporarily unavailable for {symbol}. Please try again.",
        )

    fx_rate = float(await get_usd_inr_rate())
    for candle in candles:
        candle["open"] = round(candle["open"] * fx_rate, 2)
        candle["high"] = round(candle["high"] * fx_rate, 2)
        candle["low"] = round(candle["low"] * fx_rate, 2)
        candle["close"] = round(candle["close"] * fx_rate, 2)

    result = {
        "symbol": symbol,
        "interval": interval,
        "data": candles,
        "fx_rate": fx_rate,
    }

    _chart_cache[cache_key] = {"timestamp": now, "data": result}
    return result
