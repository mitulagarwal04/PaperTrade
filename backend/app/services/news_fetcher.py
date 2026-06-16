"""News fetching service: NewsAPI primary, RSS fallback."""
import os
import logging
from datetime import datetime

import httpx
import feedparser

logger = logging.getLogger(__name__)

NEWSAPI_KEY = os.getenv("NEWSAPI_KEY", "")
NEWSAPI_URL = "https://newsapi.org/v2/everything"
HEADERS = {"User-Agent": "PaperTrade/1.0"}


def fetch_news_headlines(symbol: str, limit: int = 5) -> list[dict]:
    """Fetch latest news headlines for a symbol.

    Returns list of dicts with keys: title, url, published_at, source
    """
    results = _try_newsapi(symbol, limit)
    if results:
        logger.info("NewsAPI fetched %d articles for %s", len(results), symbol)
        return results

    results = _try_rss(symbol, limit)
    if results:
        logger.info("RSS fallback fetched %d articles for %s", len(results), symbol)
        return results

    logger.warning("No news for %s from any source", symbol)
    return []


def _try_newsapi(symbol: str, limit: int) -> list[dict]:
    if not NEWSAPI_KEY:
        return []
    try:
        params = {
            "q": symbol,
            "language": "en",
            "sortBy": "publishedAt",
            "pageSize": limit,
            "apiKey": NEWSAPI_KEY,
        }
        response = httpx.get(NEWSAPI_URL, params=params, headers=HEADERS, timeout=10)
        response.raise_for_status()
        data = response.json()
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
    except Exception:
        logger.exception("NewsAPI fetch failed for %s", symbol)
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
        return results
    except Exception:
        logger.exception("RSS fallback failed for %s", symbol)
        return []
