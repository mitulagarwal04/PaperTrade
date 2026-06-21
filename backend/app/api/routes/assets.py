"""Asset management endpoints."""
import logging
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.models.asset import Asset

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/assets", tags=["assets"])


def _asset_to_dict(asset: Asset) -> dict:
    return {
        "symbol": asset.symbol,
        "name": asset.name,
        "type": asset.asset_type,
        "exchange": asset.exchange,
        "currency": asset.currency,
        "sector": asset.sector,
        "industry": asset.industry,
        "market_cap": float(asset.market_cap) if asset.market_cap else None,
        "isin": asset.isin,
    }


@router.get("/")
async def list_assets(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    exchange: Optional[str] = None,
    sector: Optional[str] = None,
    asset_type: Optional[str] = None,
    session: AsyncSession = Depends(get_db),
) -> dict:
    """List assets with pagination and optional filters."""
    query = select(Asset).where(Asset.is_active == True)

    if exchange:
        query = query.where(Asset.exchange == exchange.upper())
    if sector:
        query = query.where(Asset.sector == sector)
    if asset_type:
        query = query.where(Asset.asset_type == asset_type)

    count_query = select(func.count()).select_from(query.subquery())
    total_result = await session.execute(count_query)
    total = total_result.scalar() or 0

    query = query.order_by(Asset.exchange, Asset.symbol).offset(skip).limit(limit)
    result = await session.execute(query)
    assets = result.scalars().all()

    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "items": [_asset_to_dict(a) for a in assets],
    }


@router.get("/search")
async def search_assets(
    q: str = Query(..., min_length=1),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    session: AsyncSession = Depends(get_db),
) -> dict:
    """Search assets by symbol or name (case-insensitive)."""
    pattern = f"%{q}%"
    query = (
        select(Asset)
        .where(Asset.is_active == True)
        .where(
            Asset.symbol.ilike(pattern) | Asset.name.ilike(pattern)
        )
    )

    count_query = select(func.count()).select_from(query.subquery())
    total_result = await session.execute(count_query)
    total = total_result.scalar() or 0

    query = query.order_by(Asset.exchange, Asset.symbol).offset(skip).limit(limit)
    result = await session.execute(query)
    assets = result.scalars().all()

    return {
        "query": q,
        "total": total,
        "skip": skip,
        "limit": limit,
        "items": [_asset_to_dict(a) for a in assets],
    }


@router.get("/{exchange}/{symbol}")
async def get_asset(
    exchange: str,
    symbol: str,
    session: AsyncSession = Depends(get_db),
) -> dict:
    """Get a single asset by composite PK (exchange, symbol)."""
    query = select(Asset).where(
        Asset.exchange == exchange.upper(),
        Asset.symbol == symbol.upper(),
    )
    result = await session.execute(query)
    asset = result.scalar_one_or_none()

    if asset is None:
        raise HTTPException(status_code=404, detail="Asset not found")

    return _asset_to_dict(asset)
