"""Twitter/X fetcher service using Twitter API v2."""
import logging
import os

import httpx

from app.utils.api_metrics import track

logger = logging.getLogger(__name__)

BEARER_TOKEN = os.getenv("BEARER_TOKEN", "")


def fetch_tweets(symbol: str, limit: int = 5) -> list[dict]:
    """Fetch recent tweets mentioning a symbol.

    Returns list of {text, author, likes, retweets, url, published_at}
    Returns empty list if BEARER_TOKEN not set.
    """
    if not BEARER_TOKEN:
        logger.warning("BEARER_TOKEN not set — skipping Twitter fetch for %s", symbol)
        return []

    try:
        headers = {"Authorization": f"Bearer {BEARER_TOKEN}"}
        params = {
            "query": f"${symbol} OR #{symbol} -is:retweet lang:en",
            "max_results": min(limit, 10),
            "tweet.fields": "public_metrics,created_at,author_id",
        }
        response = httpx.get(
            "https://api.twitter.com/2/tweets/search/recent",
            headers=headers,
            params=params,
            timeout=10,
        )
        response.raise_for_status()
        data = response.json()
        tweets = []

        for tweet in data.get("data", []):
            metrics = tweet.get("public_metrics", {})
            tweets.append({
                "text": tweet.get("text", ""),
                "author": tweet.get("author_id", ""),
                "likes": metrics.get("like_count", 0),
                "retweets": metrics.get("retweet_count", 0),
                "url": f"https://twitter.com/i/web/status/{tweet['id']}",
                "published_at": tweet.get("created_at", ""),
            })

        track("twitter", True)
        return tweets[:limit]
    except Exception:
        track("twitter", False, error="exception")
        logger.exception("Twitter fetch failed for %s", symbol)
        return []
