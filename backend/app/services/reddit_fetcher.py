"""Reddit fetcher service using public JSON endpoint."""
import logging
from datetime import datetime

import httpx

from app.utils.api_metrics import track

logger = logging.getLogger(__name__)

HEADERS = {"User-Agent": "PaperTrade/1.0"}

SUBREDDITS = ["wallstreetbets", "investing", "stocks", "crypto"]


def fetch_reddit_posts(subreddit: str, symbol: str, limit: int = 5) -> list[dict]:
    """Fetch recent posts from a subreddit mentioning the symbol.

    Returns list of {title, body, score, num_comments, url, published_at}
    """
    try:
        url = f"https://www.reddit.com/r/{subreddit}/new.json?limit={limit}"
        response = httpx.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()
        data = response.json()
        posts = []

        for child in data.get("data", {}).get("children", []):
            post = child.get("data", {})
            title = post.get("title", "")
            selftext = post.get("selftext", "")

            if symbol.upper() not in title.upper() and symbol.upper() not in selftext.upper():
                continue

            posts.append({
                "title": title,
                "body": selftext or post.get("url", ""),
                "score": post.get("score", 0),
                "num_comments": post.get("num_comments", 0),
                "url": f"https://www.reddit.com{post.get('permalink', '')}",
                "published_at": datetime.fromtimestamp(post.get("created_utc", 0)),
            })

        track("reddit", True)
        return posts[:limit]
    except Exception:
        track("reddit", False, error="exception")
        logger.exception("Reddit fetch failed for r/%s", subreddit)
        return []
