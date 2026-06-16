"""Signals API endpoints."""
import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.models.signal import AssetSignal, SentimentScore
from app.services.news_fetcher import fetch_news_headlines
from app.services.sentiment import score_text

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/signals/{symbol}/news")
async def get_news(
    symbol: str,
    limit: int = 5,
    session: AsyncSession = Depends(get_db),
):
    """Get recent news headlines for an asset."""
    symbol = symbol.upper()
    result = await session.execute(
        select(AssetSignal)
        .where(AssetSignal.symbol == symbol, AssetSignal.source_type == "news")
        .order_by(desc(AssetSignal.published_at))
        .limit(limit)
    )
    signals = result.scalars().all()

    if not signals:
        articles = fetch_news_headlines(symbol, limit)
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
    symbol = symbol.upper()
    result = await session.execute(
        select(SentimentScore)
        .where(SentimentScore.symbol == symbol)
        .order_by(desc(SentimentScore.calculated_at))
        .limit(1)
    )
    score = result.scalar_one_or_none()

    if not score:
        raise HTTPException(status_code=404, detail=f"No sentiment data for {symbol}")

    return {
        "symbol": score.symbol,
        "score": float(score.score) if score.score else 0.0,
        "news_count": score.news_count,
        "social_count": score.social_count,
        "insider_count": score.insider_count,
        "calculated_at": score.calculated_at.isoformat() if score.calculated_at else None,
    }


def _parse_dt(value: str):
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except Exception:
        return None
