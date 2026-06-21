"""PaperTrade API main application."""
import asyncio
import logging
from decimal import Decimal
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)

from app.config import get_settings
from app.database import init_db
from app.api.routes.prices import router as prices_router
from app.api.routes.orders import router as orders_router
from app.api.routes.portfolio import router as portfolio_router
from app.api.routes.charts import router as charts_router
from app.api.routes.signals import router as signals_router
from app.api.routes.assets import router as assets_router
from app.api.routes.advisor import router as advisor_router
from app.api.routes.settings import router as settings_router
from app.api.routes.asset_config import router as asset_config_router
from app.websocket.manager import ConnectionManager
from app.cache.manager import CacheManager
from app.providers.registry import ProviderRegistry
from app.tasks.order_monitor import get_order_monitor, reset_order_monitor
from app.tasks.ai_advisor import compute_all_recommendations
from app.services.fx_service import convert_to_inr

ws_manager = ConnectionManager()


MAX_BROADCAST_SYMBOLS = 20


async def broadcast_prices(app: FastAPI):
    """Background task to fetch and broadcast prices with round-robin."""
    from app.database import make_session_factory
    session_factory = make_session_factory()
    offset = 0
    sem = asyncio.Semaphore(3)

    async def fetch_one(sym: str, exchange: str | None, cache: CacheManager, registry: ProviderRegistry) -> tuple[str, dict | None]:
        async with sem:
            try:
                cached = await cache.get(sym, ttl_seconds=60)
                if cached and not cached.is_stale:
                    price_inr = await convert_to_inr(Decimal(str(cached.price)), cached.currency)
                    return sym, {
                        "price": float(price_inr),
                        "currency": "INR",
                        "source": cached.source,
                    }
                price = await registry.fetch_price(sym, exchange=exchange)
                await cache.set(sym, price)
                price_inr = await convert_to_inr(Decimal(str(price.price)), price.currency)
                return sym, {
                    "price": float(price_inr),
                    "currency": "INR",
                    "source": price.source,
                }
            except Exception:
                stale = await cache.get(sym)
                if stale:
                    price_inr = await convert_to_inr(Decimal(str(stale.price)), stale.currency)
                    return sym, {
                        "price": float(price_inr),
                        "currency": "INR",
                        "source": stale.source,
                        "is_stale": True,
                    }
                return sym, None

    while True:
        try:
            async with session_factory() as session:
                from app.models.asset import Asset
                from sqlalchemy import select

                result = await session.execute(
                    select(Asset.symbol, Asset.exchange).where(Asset.is_active == True)
                )
                all_assets = result.all()
                if not all_assets:
                    all_assets = [("AAPL", "NASDAQ"), ("MSFT", "NASDAQ"), ("GOOGL", "NASDAQ"), ("TSLA", "NASDAQ"), ("BTC", "CRYPTO"), ("ETH", "CRYPTO")]

                batch_size = min(MAX_BROADCAST_SYMBOLS, len(all_assets))
                batch = all_assets[offset:offset + batch_size]
                offset += batch_size
                if offset >= len(all_assets):
                    offset = 0

                cache = CacheManager(session)
                registry = ProviderRegistry.create_default()

                results = await asyncio.gather(*[fetch_one(sym, exch, cache, registry) for sym, exch in batch])
                prices = {sym: data for sym, data in results if data is not None}

                if prices:
                    await ws_manager.broadcast({
                        "type": "prices",
                        "data": prices,
                    })
        except Exception as e:
            print(f"Price broadcast error: {e}")

        active_count = len(all_assets)
        interval = max(1, min(30, round(3 * active_count / 50)))
        await asyncio.sleep(interval)


async def check_orders(app: FastAPI):
    """Background task to check and fill conditional orders."""
    while True:
        try:
            from app.database import make_session_factory
            from sqlalchemy.ext.asyncio import AsyncSession

            session_factory = make_session_factory()
            monitor = get_order_monitor(session_factory=session_factory)

            if monitor.session_factory is None:
                monitor.session_factory = session_factory

            await monitor._check_orders()
        except Exception as e:
            print(f"Order check error: {e}")

        await asyncio.sleep(5)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan context manager."""
    await init_db()

    app.state.ws_manager = ws_manager

    # Initialize user cash if needed
    try:
        from app.database import make_session_factory
        from sqlalchemy import select
        from app.models.portfolio import UserCash

        session_factory = make_session_factory()
        async with session_factory() as session:
            result = await session.execute(select(UserCash).limit(1))
            cash = result.scalar_one_or_none()
            if cash is None:
                cash = UserCash(total_inr=100000)
                session.add(cash)
                await session.commit()
                print("Initialized UserCash: 100,000 INR")
    except Exception as e:
        print(f"Error initializing UserCash: {e}")

    # Seed default LLM settings if not present
    try:
        from app.models.setting import AppSetting
        from sqlalchemy import select

        async with session_factory() as session:
            result = await session.execute(
                select(AppSetting).where(AppSetting.key.in_(["llm_provider", "llm_model"]))
            )
            existing = {r.key for r in result.scalars().all()}
            if "llm_provider" not in existing:
                session.add(AppSetting(key="llm_provider", value="opencode_zen"))
            if "llm_model" not in existing:
                session.add(AppSetting(key="llm_model", value="deepseek-v4-flash-free"))
            await session.commit()
    except Exception as e:
        print(f"Error seeding LLM settings: {e}")

    # Start background tasks
    app.state.price_task = asyncio.create_task(broadcast_prices(app))
    app.state.order_task = asyncio.create_task(check_orders(app))
    # app.state.advisor_task = asyncio.create_task(compute_all_recommendations(app))  # DISABLED - needs more fixes

    yield

    # Cleanup

    # Stop order monitor
    try:
        monitor = get_order_monitor()
        await monitor.stop()
    except Exception:
        pass


def create_app() -> FastAPI:
    """Application factory."""
    settings = get_settings()

    app = FastAPI(
        title="PaperTrade API",
        description="Real-time paper trading platform",
        version="0.1.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include routers
    app.include_router(prices_router, prefix="/api/v1")
    app.include_router(orders_router, prefix="/api/v1")
    app.include_router(portfolio_router, prefix="/api/v1")
    app.include_router(charts_router, prefix="/api/v1")
    app.include_router(signals_router, prefix="/api/v1")
    app.include_router(advisor_router, prefix="/api/v1")
    app.include_router(settings_router, prefix="/api/v1")
    app.include_router(asset_config_router)
    app.include_router(assets_router)

    @app.get("/")
    async def root():
        return {
            "message": "PaperTrade API",
            "version": "0.1.0",
        }

    @app.websocket("/ws/prices")
    async def websocket_prices(websocket: WebSocket):
        await ws_manager.connect(websocket)
        try:
            while True:
                data = await websocket.receive_text()
                if data == "ping":
                    await websocket.send_text("pong")
        except Exception:
            ws_manager.disconnect(websocket)

    return app


app = create_app()
