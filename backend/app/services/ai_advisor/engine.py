"""Rule-based recommendation engine.

Ports indicator calculations from frontend/src/lib/indicatorUtils.ts
to Python/pandas. Combines TA, sentiment, and insider factors into
a weighted BUY/SELL/HOLD recommendation.
"""
import math
from decimal import Decimal
from datetime import datetime, timezone

from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.signal import SentimentScore, InsiderTrade
from app.services.ai_advisor.models import RecommendationOutput, FactorBreakdown


def _calculate_rsi(prices: list[float], period: int = 14) -> float:
    if len(prices) < period + 1:
        return 50.0
    gains, losses = 0.0, 0.0
    for i in range(-period, 0):
        diff = prices[i] - prices[i - 1]
        if diff >= 0:
            gains += diff
        else:
            losses -= diff
    avg_gain = gains / period
    avg_loss = losses / period
    if avg_loss == 0:
        return 100.0
    rs = avg_gain / avg_loss
    return 100.0 - (100.0 / (1.0 + rs))


def _calculate_sma(prices: list[float], period: int) -> list[float]:
    if len(prices) < period:
        return []
    return [sum(prices[i - period:i]) / period for i in range(period, len(prices) + 1)]


def _calculate_ema(prices: list[float], period: int) -> list[float]:
    if len(prices) < period:
        return []
    multiplier = 2.0 / (period + 1)
    ema = [sum(prices[:period]) / period]
    for price in prices[period:]:
        ema.append((price - ema[-1]) * multiplier + ema[-1])
    return ema


def _calculate_macd(prices: list[float]) -> dict:
    ema12 = _calculate_ema(prices, 12)
    ema26 = _calculate_ema(prices, 26)
    if not ema12 or not ema26:
        return {"macd": 0, "signal": 0, "histogram": 0, "crossover": "neutral"}
    macd_line = ema12[-1] - ema26[-1]
    signal_line = _calculate_sma(ema12[-min(len(ema12), 9):] if len(ema12) >= 9 else ema12, 9)
    signal_val = signal_line[-1] if signal_line else 0
    crossover = "bullish" if macd_line > signal_val else "bearish" if macd_line < signal_val else "neutral"
    return {"macd": macd_line, "signal": signal_val, "histogram": macd_line - signal_val, "crossover": crossover}


def _calculate_bollinger(prices: list[float], period: int = 20) -> dict:
    if len(prices) < period:
        return {"upper": 0, "middle": 0, "lower": 0, "percent_b": 50}
    sma = sum(prices[-period:]) / period
    variance = sum((p - sma) ** 2 for p in prices[-period:]) / period
    std_dev = math.sqrt(variance)
    upper = sma + 2 * std_dev
    lower = sma - 2 * std_dev
    current = prices[-1]
    percent_b = ((current - lower) / (upper - lower)) * 100 if (upper - lower) != 0 else 50
    return {"upper": upper, "middle": sma, "lower": lower, "percent_b": percent_b}


def compute_ta_factors(ohlcv_data: list[dict]) -> list[dict]:
    """Compute all TA factors from OHLCV data."""
    if not ohlcv_data or len(ohlcv_data) < 20:
        return []

    closes = [c["close"] for c in ohlcv_data]
    volumes = [c.get("volume", 0) for c in ohlcv_data]
    factors = []

    # RSI
    rsi = _calculate_rsi(closes)
    if rsi < 30:
        rsi_signal = "bullish"
    elif rsi > 70:
        rsi_signal = "bearish"
    else:
        rsi_signal = "neutral"
    factors.append({"name": "RSI", "value": f"{rsi:.1f}", "signal": rsi_signal, "weight": 15})

    # SMA crossover (50 vs 200)
    if len(closes) >= 200:
        sma50 = _calculate_sma(closes, 50)
        sma200 = _calculate_sma(closes, 200)
        if sma50 and sma200:
            crossover = "bullish" if sma50[-1] > sma200[-1] else "bearish"
            factors.append({"name": "SMA Crossover", "value": f"50={sma50[-1]:.2f} 200={sma200[-1]:.2f}", "signal": crossover, "weight": 10})

    # MACD
    macd = _calculate_macd(closes)
    factors.append({"name": "MACD", "value": f"{macd['macd']:.2f} ({macd['crossover']})", "signal": macd["crossover"], "weight": 10})

    # Bollinger Bands
    bb = _calculate_bollinger(closes)
    bb_signal = "bullish" if bb["percent_b"] < 20 else "bearish" if bb["percent_b"] > 80 else "neutral"
    factors.append({"name": "Bollinger Bands", "value": f"%B={bb['percent_b']:.1f}", "signal": bb_signal, "weight": 10})

    # Volume trend
    if len(volumes) >= 10:
        recent_vol = sum(volumes[-5:]) / 5
        prior_vol = sum(volumes[-10:-5]) / 5
        vol_trend = "bullish" if recent_vol > prior_vol * 1.2 else "bearish" if recent_vol < prior_vol * 0.8 else "neutral"
        factors.append({"name": "Volume", "value": f"recent={recent_vol:.0f} prior={prior_vol:.0f}", "signal": vol_trend, "weight": 5})

    return factors


async def compute_sentiment_factor(symbol: str, session: AsyncSession) -> dict:
    result = await session.execute(
        select(SentimentScore)
        .where(SentimentScore.symbol == symbol)
        .order_by(desc(SentimentScore.calculated_at))
        .limit(1)
    )
    score = result.scalar_one_or_none()
    if score is None or score.score is None:
        return {"name": "Sentiment", "value": "N/A", "signal": "neutral", "weight": 25}
    val = float(score.score)
    if val > 20:
        signal = "bullish"
    elif val < -20:
        signal = "bearish"
    else:
        signal = "neutral"
    return {"name": "Sentiment", "value": f"{val:+.1f}", "signal": signal, "weight": 25}


async def compute_insider_factor(symbol: str, session: AsyncSession) -> dict:
    result = await session.execute(
        select(InsiderTrade)
        .where(InsiderTrade.symbol == symbol)
        .order_by(desc(InsiderTrade.filing_date))
        .limit(10)
    )
    trades = result.scalars().all()
    if not trades:
        return {"name": "Insider", "value": "No data", "signal": "neutral", "weight": 25}
    buys = sum(1 for t in trades if t.transaction_type and t.transaction_type.lower() == "buy")
    sells = sum(1 for t in trades if t.transaction_type and t.transaction_type.lower() == "sell")
    net = buys - sells
    if net > 2:
        signal = "bullish"
    elif net < -2:
        signal = "bearish"
    else:
        signal = "neutral"
    return {"name": "Insider", "value": f"Buys={buys} Sells={sells}", "signal": signal, "weight": 25}


async def compute_recommendation(
    symbol: str,
    session: AsyncSession,
    ohlcv_data: list[dict],
) -> RecommendationOutput:
    """Compute a recommendation using all available factors."""
    if not ohlcv_data or len(ohlcv_data) < 20:
        return RecommendationOutput(
            action="HOLD",
            confidence=None,
            factors=[FactorBreakdown(name="Data", value=f"{len(ohlcv_data)} days", signal="neutral", weight=100)],
        )

    ta_factors = compute_ta_factors(ohlcv_data)
    sentiment = await compute_sentiment_factor(symbol, session)
    insider = await compute_insider_factor(symbol, session)

    all_factors = ta_factors + [sentiment, insider]

    # Adaptive weighting: boost factors with strong signals
    total_weight = 0
    score = 0.0
    for f in all_factors:
        w = f["weight"]
        if f["signal"] == "strong_bullish" or (f["signal"] == "bullish" and abs(float(f.get("value", "0").split()[0])) > 0.8):
            w *= 1.3
        elif f["signal"] == "strong_bearish" or (f["signal"] == "bearish" and abs(float(f.get("value", "0").split()[0])) > 0.8):
            w *= 1.3
        direction = 1 if f["signal"] == "bullish" else -1 if f["signal"] == "bearish" else 0
        score += direction * w
        total_weight += w

    if total_weight == 0:
        return RecommendationOutput(action="HOLD", confidence=50, factors=[FactorBreakdown(**f) for f in all_factors])

    normalized = (score / total_weight) * 100  # -100 to +100
    confidence = min(abs(int(normalized)) + 30, 100)

    if normalized > 15:
        action = "BUY"
    elif normalized < -15:
        action = "SELL"
    else:
        action = "HOLD"

    return RecommendationOutput(
        action=action,
        confidence=confidence,
        factors=[FactorBreakdown(**f) for f in all_factors],
    )
