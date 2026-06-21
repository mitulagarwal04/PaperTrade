"""News fetching service: NewsAPI primary, Finnhub secondary, RSS fallback.

Supports multiple API keys per source (KeyRing) for rate-limit avoidance.
"""
import logging
from datetime import datetime

import httpx
import feedparser

from app.config import get_settings
from app.utils.keyring import KeyRing
from app.utils.api_metrics import track

logger = logging.getLogger(__name__)

NEWSAPI_URL = "https://newsapi.org/v2/everything"
FINNHUB_NEWS_URL = "https://finnhub.io/api/v1/company-news"
HEADERS = {"User-Agent": "PaperTrade/1.0"}

NEWSAPI_KEY_COOLDOWN = 70.0
FINNHUB_KEY_COOLDOWN = 65.0

_newsapi_keys: KeyRing | None = None
_finnhub_keys: KeyRing | None = None


def _get_newsapi_keys() -> KeyRing:
    global _newsapi_keys
    if _newsapi_keys is None:
        _newsapi_keys = KeyRing.from_env(get_settings().newsapi_key)
    return _newsapi_keys


def _get_finnhub_keys() -> KeyRing:
    global _finnhub_keys
    if _finnhub_keys is None:
        _finnhub_keys = KeyRing.from_env(get_settings().finnhub_api_key)
    return _finnhub_keys


def fetch_news_headlines(symbol: str, limit: int = 5) -> list[dict]:
    """Fetch latest news headlines for a symbol.

    Tries NewsAPI (multi-key) → Finnhub news (multi-key) → Yahoo Finance RSS.
    Returns list of dicts with keys: title, url, published_at, source
    """
    newsapi_keys = _get_newsapi_keys()
    if newsapi_keys.has_keys:
        results = _try_newsapi(symbol, limit, newsapi_keys)
        if results:
            logger.info("NewsAPI fetched %d articles for %s", len(results), symbol)
            return results

    finnhub_keys = _get_finnhub_keys()
    if finnhub_keys.has_keys:
        results = _try_finnhub_news(symbol, limit, finnhub_keys)
        if results:
            logger.info("Finnhub news fetched %d articles for %s", len(results), symbol)
            return results

    results = _try_rss(symbol, limit)
    if results:
        logger.info("RSS fallback fetched %d articles for %s", len(results), symbol)
        return results

    logger.warning("No news for %s from any source", symbol)
    return []


def _try_newsapi(symbol: str, limit: int, keys: KeyRing) -> list[dict]:
    for attempt in range(max(1, keys.key_count)):
        api_key = keys.get_key()
        if not api_key:
            break
        try:
            params = {
                "q": symbol,
                "language": "en",
                "sortBy": "publishedAt",
                "pageSize": limit,
                "apiKey": api_key,
            }
            response = httpx.get(NEWSAPI_URL, params=params, headers=HEADERS, timeout=10)
            response.raise_for_status()
            data = response.json()
            status = data.get("status", "")
            if status == "error" and "rate" in str(data.get("message", "")).lower():
                keys.mark_rate_limited(api_key, NEWSAPI_KEY_COOLDOWN)
                track("newsapi", False, rate_limited=True, error=str(data.get("message", "")))
                continue
            keys.mark_success(api_key)
            track("newsapi", True)
            articles = data.get("articles", [])
            return [
                {
                    "title": a["title"],
                    "url": a["url"],
                    "published_at": a.get("publishedAt"),
                    "source": a.get("source", {}).get("name", "NewsAPI"),
                }
                for a in articles[:limit]
            ]
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 429:
                keys.mark_rate_limited(api_key, NEWSAPI_KEY_COOLDOWN)
                track("newsapi", False, rate_limited=True, error=str(e))
                continue
            track("newsapi", False, error=str(e))
            logger.exception("NewsAPI HTTP error for %s", symbol)
            return []
        except Exception:
            track("newsapi", False, error="exception")
            logger.exception("NewsAPI fetch failed for %s", symbol)
            return []
    return []


def _try_finnhub_news(symbol: str, limit: int, keys: KeyRing) -> list[dict]:
    from datetime import timedelta, timezone

    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    week_ago = (datetime.now(timezone.utc) - timedelta(days=7)).strftime("%Y-%m-%d")

    for attempt in range(max(1, keys.key_count)):
        api_key = keys.get_key()
        if not api_key:
            break
        try:
            params = {"symbol": symbol, "from": week_ago, "to": today, "token": api_key}
            response = httpx.get(FINNHUB_NEWS_URL, params=params, timeout=10)
            response.raise_for_status()
            articles = response.json()

            if isinstance(articles, dict) and "error" in articles:
                if "rate limit" in str(articles.get("error", "")).lower():
                    keys.mark_rate_limited(api_key, FINNHUB_KEY_COOLDOWN)
                    track("finnhub_news", False, rate_limited=True, error=str(articles.get("error", "")))
                    continue

            keys.mark_success(api_key)
            track("finnhub_news", True)

            if not isinstance(articles, list):
                return []

            return [
                {
                    "title": a.get("headline", ""),
                    "url": a.get("url", ""),
                    "published_at": datetime.fromtimestamp(a["datetime"], tz=timezone.utc).isoformat()
                    if a.get("datetime") else None,
                    "source": a.get("source", "Finnhub"),
                }
                for a in articles[:limit]
            ]
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 429:
                keys.mark_rate_limited(api_key, FINNHUB_KEY_COOLDOWN)
                track("finnhub_news", False, rate_limited=True, error=str(e))
                continue
            track("finnhub_news", False, error=str(e))
            logger.exception("Finnhub news HTTP error for %s", symbol)
            return []
        except Exception:
            track("finnhub_news", False, error="exception")
            logger.exception("Finnhub news fetch failed for %s", symbol)
            return []
    return []


def _try_rss(symbol: str, limit: int) -> list[dict]:
    try:
        url = f"https://feeds.finance.yahoo.com/rss/2.0/headline?q={symbol}&region=US&lang=en-US"
        feed = feedparser.parse(url)
        results = []
        for entry in feed.entries[:limit]:
            results.append({
                "title": entry.get("title", ""),
                "url": entry.get("link", ""),
                "published_at": entry.get("published", ""),
                "source": "Yahoo Finance RSS",
            })
        track("yahoo_rss", True)
        return results
    except Exception:
        track("yahoo_rss", False, error="exception")
        logger.exception("RSS fallback failed for %s", symbol)
        return []
