"""Asset model — composite PK (exchange, symbol)."""
from datetime import datetime
from decimal import Decimal
from typing import Optional

from sqlalchemy import Index, Numeric, PrimaryKeyConstraint, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Asset(Base):
    """Tradeable asset identified by exchange + symbol."""

    __tablename__ = "assets"

    exchange: Mapped[str] = mapped_column(String(10), nullable=False)
    symbol: Mapped[str] = mapped_column(String(20), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    asset_type: Mapped[str] = mapped_column(String(20), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="USD", nullable=False)
    sector: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    industry: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    market_cap: Mapped[Optional[Decimal]] = mapped_column(Numeric(19, 2), nullable=True)
    isin: Mapped[Optional[str]] = mapped_column(String(12), nullable=True)
    is_active: Mapped[bool] = mapped_column(default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    __table_args__ = (
        PrimaryKeyConstraint("exchange", "symbol", name="pk_asset"),
        Index("ix_asset_type_active", "asset_type", "is_active"),
        Index("ix_asset_exchange", "exchange"),
    )

    def __repr__(self) -> str:
        return (
            f"<Asset(exchange={self.exchange}, symbol={self.symbol}, "
            f"name={self.name}, type={self.asset_type})>"
        )
