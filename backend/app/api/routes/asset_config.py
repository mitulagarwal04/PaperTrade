import json
import os
from typing import List, Optional

from fastapi import APIRouter, Body, Query
from pydantic import BaseModel

_CONFIG_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "seed", "stock_config.json")

router = APIRouter(prefix="/api/v1/asset-config", tags=["asset-config"])


def _load_config() -> List[dict]:
    with open(_CONFIG_PATH, "r") as f:
        return json.load(f)


def _save_config(config: List[dict]) -> None:
    with open(_CONFIG_PATH, "w") as f:
        json.dump(config, f, indent=2)


class AssetConfigItem(BaseModel):
    exchange: str
    symbol: str
    name: str
    asset_type: str
    currency: str
    is_active: bool


class AssetConfigList(BaseModel):
    total: int
    items: List[AssetConfigItem]


class ToggleRequest(BaseModel):
    entries: List[dict]


class ToggleBatchRequest(BaseModel):
    exchange: Optional[str] = None
    asset_type: Optional[str] = None
    is_active: bool


@router.get("/", response_model=AssetConfigList)
async def list_config(
    exchange: Optional[str] = Query(None),
    asset_type: Optional[str] = Query(None),
    is_active: Optional[bool] = Query(None),
    search: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
):
    config = _load_config()

    if exchange:
        config = [c for c in config if c["exchange"] == exchange.upper()]
    if asset_type:
        config = [c for c in config if c["asset_type"] == asset_type.lower()]
    if is_active is not None:
        config = [c for c in config if c["is_active"] == is_active]
    if search:
        pattern = search.lower()
        config = [c for c in config if pattern in c["symbol"].lower() or pattern in c["name"].lower()]

    total = len(config)
    items = config[skip: skip + limit]

    return AssetConfigList(
        total=total,
        items=[AssetConfigItem(**i) for i in items],
    )


@router.patch("/toggle")
async def toggle_assets(req: ToggleRequest):
    config = _load_config()
    lookup = {}
    for entry in config:
        lookup[(entry["exchange"], entry["symbol"])] = entry
    updated = []
    for item in req.entries:
        key = (item.get("exchange", "").upper(), item.get("symbol", "").upper())
        if key in lookup:
            lookup[key]["is_active"] = bool(item.get("is_active", True))
            updated.append(key)
    _save_config(config)
    from app.database import make_session_factory
    from app.models.asset import Asset
    from sqlalchemy import update
    sf = make_session_factory()
    async with sf() as session:
        for key in updated:
            await session.execute(
                update(Asset)
                .where(Asset.exchange == key[0], Asset.symbol == key[1])
                .values(is_active=lookup[key]["is_active"])
            )
        await session.commit()
    return {"updated": len(updated)}


@router.patch("/toggle-batch")
async def toggle_batch(req: ToggleBatchRequest):
    config = _load_config()
    count = 0
    for entry in config:
        match = True
        if req.exchange and entry["exchange"] != req.exchange.upper():
            match = False
        if req.asset_type and entry["asset_type"] != req.asset_type.lower():
            match = False
        if match:
            entry["is_active"] = req.is_active
            count += 1
    _save_config(config)
    from app.database import make_session_factory
    from app.models.asset import Asset
    from sqlalchemy import update
    sf = make_session_factory()
    async with sf() as session:
        stmt = update(Asset).values(is_active=req.is_active)
        if req.exchange:
            stmt = stmt.where(Asset.exchange == req.exchange.upper())
        if req.asset_type:
            stmt = stmt.where(Asset.asset_type == req.asset_type.lower())
        await session.execute(stmt)
        await session.commit()
    return {"updated": count}
