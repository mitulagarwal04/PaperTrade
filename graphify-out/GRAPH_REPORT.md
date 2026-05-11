# Graph Report - .  (2026-05-06)

## Corpus Check
- Corpus is ~42,138 words - fits in a single context window. You may not need a graph.

## Summary
- 620 nodes · 1702 edges · 25 communities detected
- Extraction: 51% EXTRACTED · 49% INFERRED · 0% AMBIGUOUS · INFERRED: 842 edges (avg confidence: 0.52)
- Token cost: 0 input · 0 output

## God Nodes (most connected - your core abstractions)
1. `OrderSide` - 95 edges
2. `Order` - 82 edges
3. `TradeFill` - 80 edges
4. `OrderType` - 72 edges
5. `UserCash` - 65 edges
6. `OrderStatus` - 64 edges
7. `AssetPrice` - 59 edges
8. `PortfolioService` - 57 edges
9. `OrderService` - 54 edges
10. `ProviderRegistry` - 50 edges

## Surprising Connections (you probably didn't know these)
- `Graph Report` --references--> `PaperTrade Project`  [INFERRED]
  graphify-out/GRAPH_REPORT.md → CLAUDE.md
- `Provider Abstraction Pattern` --realized_by--> `BaseProvider (Abstract Class)`  [INFERRED]
  README.md → docs/superpowers/plans/2026-04-15-phase-1-data-infrastructure.md
- `Provider Fallback Chain` --realized_by--> `ProviderRegistry`  [INFERRED]
  README.md → docs/superpowers/plans/2026-04-15-phase-1-data-infrastructure.md
- `Stale-While-Revalidate Pattern` --realized_by--> `CacheManager`  [INFERRED]
  README.md → docs/superpowers/plans/2026-04-15-phase-1-data-infrastructure.md
- `Graceful Degradation Pattern` --realized_by--> `PriceService`  [INFERRED]
  README.md → docs/superpowers/plans/2026-04-15-phase-1-data-infrastructure.md

## Communities

### Community 0 - "Community 0"
Cohesion: 0.03
Nodes (7): ApiError, React, addToRemoveQueue(), dispatch(), genId(), reducer(), toast()

### Community 1 - "Community 1"
Cohesion: 0.07
Nodes (82): Enum, ExecutionService, Execution service with simulated slippage and latency., Handles order execution with simulated market conditions., Execute a limit order if conditions are met.          Args:             order: T, Initialize execution service.          Args:             provider_registry: Regi, Check if stop order trigger condition is met.          Stop-loss:         - BUY:, Execute a stop order that has been triggered.          Stop orders execute at ma (+74 more)

### Community 2 - "Community 2"
Cohesion: 0.05
Nodes (52): ABC, BaseProvider, ProviderError, RateLimitError, Raised when rate limit is hit., Abstract base class for all data providers., Fetch current price for symbol., Check if provider is reachable and healthy. (+44 more)

### Community 3 - "Community 3"
Cohesion: 0.08
Nodes (59): BaseModel, CacheManager, get_portfolio(), get_positions(), get_trade_history(), PortfolioLot, PortfolioSnapshot, PortfolioSummaryResponse (+51 more)

### Community 4 - "Community 4"
Cohesion: 0.06
Nodes (58): aiohttp, aiosqlite, Alembic, Alpha Vantage Data Source, AssetPrice Schema, asyncpg, BaseProvider (Abstract Class), broadcast_prices Back ground Task (+50 more)

### Community 5 - "Community 5"
Cohesion: 0.06
Nodes (33): event_loop(), Test configuration and fixtures., Create event loop for async tests., Create a fresh database session for each test., Create test user cash., session(), user_cash(), Base (+25 more)

### Community 6 - "Community 6"
Cohesion: 0.07
Nodes (11): Tests for chart data endpoints., Verify invalid range query param returns 422 validation error., Verify invalid interval query param returns 422 validation error., Verify TTL values for different resolutions., Test the get_chart_data endpoint with mocked yfinance., Verify all 7 INTERVAL_MAP entries return correct period/interval combos., test_invalid_interval_returns_422(), test_invalid_range_returns_422() (+3 more)

### Community 7 - "Community 7"
Cohesion: 0.11
Nodes (12): broadcast_prices(), check_orders(), lifespan(), PaperTrade API main application., Background task to fetch and broadcast prices., Background task to check and fill conditional orders., Application lifespan context manager., ConnectionManager (+4 more)

### Community 8 - "Community 8"
Cohesion: 0.2
Nodes (2): calcMACD(), calcMACD_EMA()

### Community 9 - "Community 9"
Cohesion: 0.29
Nodes (2): getCellValue(), rowComparator()

### Community 10 - "Community 10"
Cohesion: 0.4
Nodes (5): _get_cache_ttl(), get_chart_data(), Chart data endpoints., Get cache TTL based on interval resolution., Get historical OHLC chart data for an asset.      Uses yfinance via an executor

### Community 11 - "Community 11"
Cohesion: 0.4
Nodes (4): Test AAPL as comparison., Test yfinance directly., test_aapl(), test_yfinance_direct()

### Community 12 - "Community 12"
Cohesion: 0.67
Nodes (3): BaseSettings, get_settings(), Settings

### Community 13 - "Community 13"
Cohesion: 1.0
Nodes (3): PaperTrade Frontend Application, Vite Build Tool, Vite Logo (SVG)

### Community 14 - "Community 14"
Cohesion: 1.0
Nodes (0): 

### Community 15 - "Community 15"
Cohesion: 1.0
Nodes (0): 

### Community 16 - "Community 16"
Cohesion: 1.0
Nodes (0): 

### Community 17 - "Community 17"
Cohesion: 1.0
Nodes (1): Verify OHLC data is returned with correct shape for a valid symbol.

### Community 18 - "Community 18"
Cohesion: 1.0
Nodes (1): Verify 503 when yfinance returns empty DataFrame.

### Community 19 - "Community 19"
Cohesion: 1.0
Nodes (1): Verify cached data is returned without calling yfinance again.

### Community 20 - "Community 20"
Cohesion: 1.0
Nodes (1): Verify stale cached data is returned when yfinance fails.

### Community 21 - "Community 21"
Cohesion: 1.0
Nodes (1): Validate symbol format - alphanumeric with limited special chars.

### Community 22 - "Community 22"
Cohesion: 1.0
Nodes (1): Ensure currency is 3-letter code.

### Community 23 - "Community 23"
Cohesion: 1.0
Nodes (1): Coverage Report Favicon (32x32)

### Community 24 - "Community 24"
Cohesion: 1.0
Nodes (1): Keyboard Shortcuts Toggle Icon

## Knowledge Gaps
- **46 isolated node(s):** `Test yfinance directly.`, `Test AAPL as comparison.`, `Tests for chart data endpoints.`, `Verify all 7 INTERVAL_MAP entries return correct period/interval combos.`, `Verify TTL values for different resolutions.` (+41 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **Thin community `Community 14`** (1 nodes): `eslint.config.js`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 15`** (1 nodes): `postcss.config.js`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 16`** (1 nodes): `vite-env.d.ts`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 17`** (1 nodes): `Verify OHLC data is returned with correct shape for a valid symbol.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 18`** (1 nodes): `Verify 503 when yfinance returns empty DataFrame.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 19`** (1 nodes): `Verify cached data is returned without calling yfinance again.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 20`** (1 nodes): `Verify stale cached data is returned when yfinance fails.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 21`** (1 nodes): `Validate symbol format - alphanumeric with limited special chars.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 22`** (1 nodes): `Ensure currency is 3-letter code.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 23`** (1 nodes): `Coverage Report Favicon (32x32)`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 24`** (1 nodes): `Keyboard Shortcuts Toggle Icon`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `PaperTrade API main application.` connect `Community 7` to `Community 2`, `Community 3`?**
  _High betweenness centrality (0.171) - this node is a cross-community bridge._
- **Why does `React` connect `Community 0` to `Community 4`?**
  _High betweenness centrality (0.128) - this node is a cross-community bridge._
- **Why does `UserCash` connect `Community 3` to `Community 1`, `Community 2`, `Community 5`, `Community 7`?**
  _High betweenness centrality (0.126) - this node is a cross-community bridge._
- **Are the 91 inferred relationships involving `OrderSide` (e.g. with `Tests for order management.` and `Create test user cash.`) actually correct?**
  _`OrderSide` has 91 INFERRED edges - model-reasoned connections that need verification._
- **Are the 78 inferred relationships involving `Order` (e.g. with `Tests for order management.` and `Create test user cash.`) actually correct?**
  _`Order` has 78 INFERRED edges - model-reasoned connections that need verification._
- **Are the 76 inferred relationships involving `TradeFill` (e.g. with `Tests for order management.` and `Create test user cash.`) actually correct?**
  _`TradeFill` has 76 INFERRED edges - model-reasoned connections that need verification._
- **Are the 68 inferred relationships involving `OrderType` (e.g. with `Tests for order management.` and `Create test user cash.`) actually correct?**
  _`OrderType` has 68 INFERRED edges - model-reasoned connections that need verification._