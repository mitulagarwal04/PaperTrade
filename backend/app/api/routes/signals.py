"""Signals API endpoints."""
import asyncio
import logging
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.models.asset import Asset
from app.models.signal import AssetSignal, SentimentScore, InsiderTrade
from app.services.news_fetcher import fetch_news_headlines
from app.services.reddit_fetcher import fetch_reddit_posts
from app.services.twitter_fetcher import fetch_tweets
from app.services.sec_fetcher import fetch_insider_filings
from app.services.sentiment import score_text

logger = logging.getLogger(__name__)
router = APIRouter()


async def _require_active(symbol: str, session: AsyncSession) -> str:
    symbol = symbol.upper().removesuffix(".NS")
    result = await session.execute(
        select(Asset).where(Asset.symbol == symbol, Asset.is_active == True)
    )
    if result.scalar_one_or_none() is None:
        raise HTTPException(status_code=404, detail="Asset not found or inactive")
    return symbol


@router.get("/signals/{symbol}/news")
async def get_news(
    symbol: str,
    limit: int = 5,
    session: AsyncSession = Depends(get_db),
):
    """Get recent news headlines for an asset."""
    symbol = await _require_active(symbol, session)
    result = await session.execute(
        select(AssetSignal)
        .where(AssetSignal.symbol == symbol, AssetSignal.source_type == "news")
        .order_by(desc(AssetSignal.published_at))
        .limit(limit)
    )
    signals = result.scalars().all()

    if not signals:
        articles = await asyncio.to_thread(fetch_news_headlines, symbol, limit)
        for article in articles:
            signal = AssetSignal(
                symbol=symbol,
                source_type="news",
                source_name="newsapi" if article.get("source") == "NewsAPI" else "rss",
                title=article["title"],
                url=article["url"],
                published_at=_parse_dt(article["published_at"]),
                sentiment_score=score_text(article["title"]),
            )
            session.add(signal)
        await session.commit()
        result = await session.execute(
            select(AssetSignal)
            .where(AssetSignal.symbol == symbol, AssetSignal.source_type == "news")
            .order_by(desc(AssetSignal.published_at))
            .limit(limit)
        )
        signals = result.scalars().all()

    return {
        "symbol": symbol,
        "count": len(signals),
        "data": [
            {
                "title": s.title,
                "url": s.url,
                "published_at": s.published_at.isoformat() if s.published_at else None,
                "source": s.source_name,
                "sentiment": float(s.sentiment_score) if s.sentiment_score else 0.0,
            }
            for s in signals
        ],
    }


@router.get("/signals/{symbol}/sentiment")
async def get_sentiment(
    symbol: str,
    session: AsyncSession = Depends(get_db),
):
    """Get aggregated sentiment score for an asset."""
    symbol = await _require_active(symbol, session)
    result = await session.execute(
        select(SentimentScore)
        .where(SentimentScore.symbol == symbol)
        .order_by(desc(SentimentScore.calculated_at))
        .limit(1)
    )
    score = result.scalar_one_or_none()

    if not score:
        return {
            "symbol": symbol,
            "score": 0.0,
            "news_count": 0,
            "social_count": 0,
            "insider_count": 0,
            "calculated_at": None,
        }

    return {
        "symbol": score.symbol,
        "score": float(score.score) if score.score else 0.0,
        "news_count": score.news_count,
        "social_count": score.social_count,
        "insider_count": score.insider_count,
        "calculated_at": score.calculated_at.isoformat() if score.calculated_at else None,
    }


@router.get("/signals/{symbol}/social")
async def get_social(
    symbol: str,
    limit: int = 5,
    session: AsyncSession = Depends(get_db),
):
    """Get social media posts for an asset."""
    symbol = await _require_active(symbol, session)
    result = await session.execute(
        select(AssetSignal)
        .where(AssetSignal.symbol == symbol, AssetSignal.source_type == "social")
        .order_by(desc(AssetSignal.published_at))
        .limit(limit)
    )
    signals = result.scalars().all()

    if not signals:
        subreddits = ["wallstreetbets", "investing", "stocks", "crypto"]
        results = await asyncio.gather(
            *[asyncio.to_thread(fetch_reddit_posts, sr, symbol, limit) for sr in subreddits],
            asyncio.to_thread(fetch_tweets, symbol, limit),
        )

        for i, subreddit in enumerate(subreddits):
            for post in results[i]:
                signal = AssetSignal(
                    symbol=symbol,
                    source_type="social",
                    source_name=f"reddit-{subreddit}",
                    title=post["title"],
                    body=post["body"],
                    published_at=post["published_at"],
                    sentiment_score=score_text(post["title"]),
                )
                session.add(signal)

        tweets = results[-1]
        for tweet in tweets:
            signal = AssetSignal(
                symbol=symbol,
                source_type="social",
                source_name="twitter",
                title=tweet["text"],
                published_at=_parse_dt(tweet["published_at"]),
                sentiment_score=score_text(tweet["text"]),
            )
            session.add(signal)

        await session.commit()

    result = await session.execute(
        select(AssetSignal)
        .where(AssetSignal.symbol == symbol, AssetSignal.source_type == "social")
        .order_by(desc(AssetSignal.published_at))
        .limit(limit)
    )
    signals = result.scalars().all()

    return {
        "symbol": symbol,
        "count": len(signals),
        "data": [
            {
                "title": s.title,
                "body": s.body,
                "source": s.source_name,
                "url": s.url,
                "published_at": s.published_at.isoformat() if s.published_at else None,
                "sentiment": float(s.sentiment_score) if s.sentiment_score else 0.0,
            }
            for s in signals
        ],
    }


@router.get("/signals/{symbol}/insider")
async def get_insider(
    symbol: str,
    limit: int = 5,
    session: AsyncSession = Depends(get_db),
):
    """Get insider trading filings for an asset."""
    symbol = await _require_active(symbol, session)
    result = await session.execute(
        select(InsiderTrade)
        .where(InsiderTrade.symbol == symbol)
        .order_by(desc(InsiderTrade.filing_date))
        .limit(limit)
    )
    filings = result.scalars().all()

    if not filings:
        fetched = await asyncio.to_thread(fetch_insider_filings, symbol, symbol, limit)
        for filing in fetched:
            trade = InsiderTrade(
                symbol=symbol,
                insider_name=symbol,
                relationship="",
                transaction_type="",
                shares=0,
                price=0,
                total_value=0,
                filing_date=_parse_dt(filing["filing_date"]),
            )
            session.add(trade)

            signal = AssetSignal(
                symbol=symbol,
                source_type="insider",
                source_name="sec_edgar",
                title=filing["form_type"],
                url=filing["link"],
                published_at=_parse_dt(filing["filing_date"]),
            )
            session.add(signal)

        await session.commit()
        result = await session.execute(
            select(InsiderTrade)
            .where(InsiderTrade.symbol == symbol)
            .order_by(desc(InsiderTrade.filing_date))
            .limit(limit)
        )
        filings = result.scalars().all()

    return {
        "symbol": symbol,
        "count": len(filings),
        "data": [
            {
                "insider_name": f.insider_name,
                "transaction_type": f.transaction_type,
                "shares": f.shares,
                "price": float(f.price) if f.price else 0,
                "total_value": float(f.total_value) if f.total_value else 0,
                "filing_date": f.filing_date.isoformat() if f.filing_date else None,
            }
            for f in filings
        ],
    }


def _parse_dt(value: str):
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except Exception:
        return None
