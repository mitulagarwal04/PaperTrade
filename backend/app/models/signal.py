from datetime import datetime
from app.database import Base
from sqlalchemy import Column, Integer, String, Text, Numeric, DateTime, Boolean
from sqlalchemy import JSON


class AssetSignal(Base):
    __tablename__ = "asset_signals"
    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String(10), nullable=False, index=True)
    source_type = Column(String(20), nullable=False)
    source_name = Column(String(50), nullable=False)
    title = Column(Text)
    body = Column(Text)
    url = Column(Text)
    sentiment_score = Column(Numeric(4, 3))
    published_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)


class SentimentScore(Base):
    __tablename__ = "sentiment_scores"
    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String(10), nullable=False, index=True)
    score = Column(Numeric(5, 2))
    news_count = Column(Integer, default=0)
    social_count = Column(Integer, default=0)
    insider_count = Column(Integer, default=0)
    calculated_at = Column(DateTime(timezone=True), default=datetime.utcnow)


class InsiderTrade(Base):
    __tablename__ = "insider_trades"
    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String(10), nullable=False, index=True)
    insider_name = Column(Text)
    relationship = Column(Text)
    transaction_type = Column(String(10))
    shares = Column(Integer)
    price = Column(Numeric(12, 2))
    total_value = Column(Numeric(12, 2))
    filing_date = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)


class AIRecommendation(Base):
    __tablename__ = "ai_recommendations"
    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String(10), nullable=False, index=True)
    action = Column(String(10), nullable=False)
    confidence = Column(Integer, nullable=True)
    explanation = Column(Text, nullable=True)
    factors = Column(JSON, nullable=True)
    is_llm_generated = Column(Boolean, default=False)
    calculated_at = Column(DateTime(timezone=True), default=datetime.utcnow)
