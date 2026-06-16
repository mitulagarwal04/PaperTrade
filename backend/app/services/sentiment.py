"""Sentiment analysis service using VADER."""
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

_sentiment_analyzer: SentimentIntensityAnalyzer | None = None


def _init_analyzer() -> SentimentIntensityAnalyzer:
    global _sentiment_analyzer
    if _sentiment_analyzer is None:
        _sentiment_analyzer = SentimentIntensityAnalyzer()
    return _sentiment_analyzer


def score_text(text: str) -> float:
    """Returns VADER compound score [-1.0, +1.0]."""
    if not text:
        return 0.0
    analyzer = _init_analyzer()
    return analyzer.polarity_scores(text)["compound"]


def aggregate_score(scores: list[float]) -> float:
    """Simple arithmetic mean of VADER scores."""
    if not scores:
        return 0.0
    return sum(scores) / len(scores)


def bulk_score(items: list[str]) -> list[float]:
    """Score multiple texts in one pass."""
    return [score_text(item) for item in items]
