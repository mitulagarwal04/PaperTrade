"""ApiMetrics — in-memory request counters for all external API calls.

Tracks requests, successes, failures, and rate-limits per provider.
Counters reset on server restart (ephemeral). Thread-safe via GIL.
"""
import time
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class ProviderStats:
    total: int = 0
    success: int = 0
    failure: int = 0
    rate_limited: int = 0
    last_request_at: float = 0.0
    last_error: str = ""
    daily_limit: Optional[int] = None
    daily_reset_at: float = 0.0
    _daily_count: int = 0

    @property
    def daily_remaining(self) -> Optional[int]:
        if self.daily_limit is None:
            return None
        if time.time() > self.daily_reset_at:
            return self.daily_limit
        return max(0, self.daily_limit - self._daily_count)

    def to_dict(self) -> dict:
        return {
            "total": self.total,
            "success": self.success,
            "failure": self.failure,
            "rate_limited": self.rate_limited,
            "last_request_ago_secs": round(time.time() - self.last_request_at, 1) if self.last_request_at else None,
            "last_error": self.last_error,
            "daily_limit": self.daily_limit,
            "daily_remaining": self.daily_remaining,
        }


PROVIDER_CONFIG = {
    "yfinance": {"daily_limit": 2000},
    "alphavantage": {"daily_limit": 500},
    "finnhub": {"daily_limit": 5000},
    "coingecko": {"daily_limit": 1000},
    "binance": {"daily_limit": 100000},
    "newsapi": {"daily_limit": 500},
    "finnhub_news": {"daily_limit": 5000},
    "yahoo_rss": {"daily_limit": None},
    "reddit": {"daily_limit": None},
    "twitter": {"daily_limit": 500000},
    "sec_edgar": {"daily_limit": 10000},
    "frankfurter": {"daily_limit": 1000},
    "opencode_zen": {"daily_limit": None},
    "nvidia": {"daily_limit": None},
    "deepseek": {"daily_limit": None},
    "anthropic": {"daily_limit": None},
}


class ApiMetrics:
    """Global singleton for tracking external API request counts."""

    def __init__(self):
        self._stats: dict[str, ProviderStats] = {}
        for name, cfg in PROVIDER_CONFIG.items():
            s = ProviderStats(daily_limit=cfg.get("daily_limit"))
            s.daily_reset_at = time.time() + 86400
            self._stats[name] = s

    def record(self, provider: str, success: bool, rate_limited: bool = False, error: str = ""):
        if provider not in self._stats:
            self._stats[provider] = ProviderStats()
        s = self._stats[provider]
        now = time.time()
        s.total += 1
        s.last_request_at = now
        if now > s.daily_reset_at:
            s._daily_count = 0
            s.daily_reset_at = now + 86400
        s._daily_count += 1
        if success:
            s.success += 1
            s.last_error = ""
        else:
            s.failure += 1
            s.last_error = error[:200]
        if rate_limited:
            s.rate_limited += 1

    def get_all(self) -> dict[str, dict]:
        result = {}
        for name, s in self._stats.items():
            if s.total > 0:
                result[name] = s.to_dict()
            else:
                result[name] = {**s.to_dict()}
        return result

    def reset(self):
        for name, cfg in PROVIDER_CONFIG.items():
            s = ProviderStats(daily_limit=cfg.get("daily_limit"))
            s.daily_reset_at = time.time() + 86400
            self._stats[name] = s


_metrics: Optional[ApiMetrics] = None


def get_metrics() -> ApiMetrics:
    global _metrics
    if _metrics is None:
        _metrics = ApiMetrics()
    return _metrics


def track(provider: str, success: bool, rate_limited: bool = False, error: str = ""):
    """Convenience function to record a single API call result."""
    get_metrics().record(provider, success, rate_limited=rate_limited, error=error)
