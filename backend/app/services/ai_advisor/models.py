from pydantic import BaseModel, Field
from typing import Literal, Optional


class FactorBreakdown(BaseModel):
    name: str = Field(description="Factor name, e.g. RSI, MACD, Sentiment")
    value: str = Field(description="Current numeric value or state")
    signal: Literal["bullish", "bearish", "neutral"] = Field(
        description="Directional signal from this factor"
    )
    weight: float = Field(ge=0, le=100, description="Contribution weight %")


class RecommendationOutput(BaseModel):
    action: Literal["BUY", "SELL", "HOLD"] = Field(
        description="Trading recommendation"
    )
    confidence: Optional[int] = Field(
        ge=0, le=100, description="Confidence score 0-100, null if insufficient data"
    )
    explanation: Optional[str] = Field(
        default=None,
        description="Natural language explanation, null until LLM generates it",
    )
    factors: list[FactorBreakdown] = Field(
        default_factory=list,
        description="Breakdown of each factor's contribution",
    )


class AdvisorRequest(BaseModel):
    symbol: str
    force_refresh: bool = False
