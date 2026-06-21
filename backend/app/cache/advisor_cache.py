"""AI recommendation in-memory cache."""
import time
from typing import Any


_rec_cache: dict[str, dict[str, Any]] = {}


def get_cached_rec(symbol: str) -> dict | None:
    entry = _rec_cache.get(symbol.upper())
    if entry and (time.time() - entry["timestamp"]) < entry.get("ttl", 300):
        return entry["data"]
    return None


def set_cached_rec(symbol: str, data: dict, ttl_seconds: int = 300) -> None:
    _rec_cache[symbol.upper()] = {
        "data": data,
        "timestamp": time.time(),
        "ttl": ttl_seconds,
    }


def invalidate_cached_rec(symbol: str) -> None:
    _rec_cache.pop(symbol.upper(), None)
