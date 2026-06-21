"""Seed assets from CSV files with yfinance sector enrichment."""
import csv
import json
import os
from typing import List, Optional, Tuple

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.asset import Asset

_DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
_CONFIG_PATH = os.path.join(os.path.dirname(__file__), "stock_config.json")


def _load_active_set() -> dict:
    if not os.path.exists(_CONFIG_PATH):
        return {}
    with open(_CONFIG_PATH, "r") as f:
        entries = json.load(f)
    return {(e["exchange"], e["symbol"]): e.get("is_active", True) for e in entries}


async def seed_assets(session: AsyncSession) -> int:
    """Read CSVs from data/ directory and insert assets.

    Returns number of assets inserted (0 if already seeded).
    """
    existing = await session.execute(select(Asset).limit(1))
    if existing.scalar_one_or_none() is not None:
        return 0

    active_set = _load_active_set()

    rows: List[dict] = []
    for filename in sorted(os.listdir(_DATA_DIR)):
        if not filename.endswith(".csv"):
            continue
        filepath = os.path.join(_DATA_DIR, filename)
        with open(filepath, newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                rows.append(row)

    total = len(rows)
    batch_size = 500
    for i in range(0, total, batch_size):
        batch = rows[i : i + batch_size]
        session.add_all(
            [
                Asset(
                    exchange=r["exchange"],
                    symbol=r["symbol"],
                    name=r["name"],
                    asset_type=r["asset_type"],
                    currency=r.get("currency", "USD"),
                    is_active=active_set.get(
                        (r["exchange"], r["symbol"]), True
                    ),
                )
                for r in batch
            ]
        )
    await session.commit()

    await _enrich_sector(session)

    return total


async def _enrich_sector(session: AsyncSession) -> None:
    """Fetch sector/industry for stock assets missing sector info."""
    result = await session.execute(
        select(Asset).where(
            Asset.asset_type == "stock", Asset.sector.is_(None)
        )
    )
    assets: List[Asset] = list(result.scalars().all())

    batch_size = 50
    for i in range(0, len(assets), batch_size):
        batch = assets[i : i + batch_size]
        await _fetch_sector_info_batch(batch)
        for asset in batch:
            session.add(asset)
        await session.commit()


async def _fetch_sector_info_batch(assets: List[Asset]) -> None:
    """Fetch sector info for a batch of assets using yfinance."""
    import asyncio
    import yfinance as yf

    async def fetch_one(asset: Asset) -> Optional[Tuple[str, str]]:
        ticker_symbol = (
            f"{asset.symbol}.NS" if asset.exchange == "NSE" else asset.symbol
        )
        return await asyncio.to_thread(
            _get_sector_industry, ticker_symbol
        )

    results = await asyncio.gather(
        *[fetch_one(a) for a in assets], return_exceptions=True
    )

    for asset, result in zip(assets, results):
        if isinstance(result, Exception):
            continue
        if result is not None:
            sector, industry = result
            asset.sector = sector
            asset.industry = industry


def _get_sector_industry(ticker_symbol: str) -> Optional[Tuple[str, str]]:
    """Get sector and industry for a ticker via yfinance."""
    try:
        ticker = yf.Ticker(ticker_symbol)
        info = ticker.info
        sector = info.get("sector")
        industry = info.get("industry")
        if sector or industry:
            return sector, industry
    except Exception:
        pass
    return None
