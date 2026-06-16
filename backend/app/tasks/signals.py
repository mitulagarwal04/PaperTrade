"""Signal sync tasks."""
import logging

from app.services.news_fetcher import fetch_news_headlines
from app.services.reddit_fetcher import fetch_reddit_posts
from app.services.twitter_fetcher import fetch_tweets
from app.services.sec_fetcher import fetch_insider_filings
from app.services.sentiment import score_text, aggregate_score
from app.models.signal import AssetSignal, SentimentScore
from sqlalchemy import select

logger = logging.getLogger(__name__)

SUBREDDITS = ["wallstreetbets", "investing", "stocks", "crypto"]


def sync_symbol_signals(symbol: str, session) -> None:
    """Fetch and store all signal types for a single symbol."""
    try:
        news = fetch_news_headlines(symbol, 5)
        for item in news:
            session.add(AssetSignal(
                symbol=symbol,
                source_type="news",
                source_name="newsapi",
                title=item["title"],
                url=item["url"],
                sentiment_score=score_text(item["title"]),
            ))

        for subreddit in SUBREDDITS:
            posts = fetch_reddit_posts(subreddit, symbol, 5)
            for post in posts:
                session.add(AssetSignal(
                    symbol=symbol,
                    source_type="social",
                    source_name=f"reddit-{subreddit}",
                    title=post["title"],
                    body=post["body"],
                    sentiment_score=score_text(post["title"]),
                ))

        tweets = fetch_tweets(symbol, 5)
        for tweet in tweets:
            session.add(AssetSignal(
                symbol=symbol,
                source_type="social",
                source_name="twitter",
                title=tweet["text"],
                sentiment_score=score_text(tweet["text"]),
            ))

        insiders = fetch_insider_filings(symbol, symbol, 5)
        for filing in insiders:
            session.add(AssetSignal(
                symbol=symbol,
                source_type="insider",
                source_name="sec_edgar",
                title=filing["form_type"],
                url=filing["link"],
            ))

        session.commit()

        result = session.execute(select(AssetSignal).where(AssetSignal.symbol == symbol))
        signals = result.scalars().all()
        scores = [float(s.sentiment_score or 0.0) for s in signals]
        agg = aggregate_score(scores)

        session.add(SentimentScore(
            symbol=symbol,
            score=round(agg * 100, 2),
            news_count=len(news),
            social_count=len(tweets) + sum(
                len(fetch_reddit_posts(r, symbol, 5) or [])
                for r in SUBREDDITS
            ),
            insider_count=len(insiders),
        ))
        session.commit()
    except Exception:
        logger.exception("Signal sync failed for %s", symbol)
