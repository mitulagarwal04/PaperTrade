"""Sentiment hot cache manager."""
import time
from typing import Any


_signal_cache: dict[str, dict[str, Any]] = {}


def get_signal_sentiment(symbol: str) -> dict | None:
    """Get cached sentiment score for a symbol."""
    entry = _signal_cache.get(symbol.upper())
    if entry and (time.time() - entry["timestamp"]) < entry.get("ttl", 900):
        return entry["data"]
    return None


def set_signal_sentiment(symbol: str, data: dict, ttl_seconds: int = 900) -> None:
    """Cache sentiment score for a symbol."""
    _signal_cache[symbol.upper()] = {
        "data": data,
        "timestamp": time.time(),
        "ttl": ttl_seconds,
    }


def invalidate_signal_sentiment(symbol: str) -> None:
    """Remove cached sentiment for a symbol."""
    _signal_cache.pop(symbol.upper(), None)
