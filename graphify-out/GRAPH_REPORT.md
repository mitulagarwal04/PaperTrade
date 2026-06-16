# Graph Report - .  (2026-05-11)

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

### Community 0 - "Frontend API & App Core"
Cohesion: 0.03
Nodes (7): ApiError, React, addToRemoveQueue(), dispatch(), genId(), reducer(), toast()

### Community 1 - "Order Execution Service"
Cohesion: 0.07
Nodes (82): Enum, ExecutionService, Execution service with simulated slippage and latency., Handles order execution with simulated market conditions., Execute a limit order if conditions are met.          Args:             order: T, Initialize execution service.          Args:             provider_registry: Regi, Check if stop order trigger condition is met.          Stop-loss:         - BUY:, Execute a stop order that has been triggered.          Stop orders execute at ma (+74 more)

### Community 2 - "Data Provider Base"
Cohesion: 0.05
Nodes (52): ABC, BaseProvider, ProviderError, RateLimitError, Raised when rate limit is hit., Abstract base class for all data providers., Fetch current price for symbol., Check if provider is reachable and healthy. (+44 more)

### Community 3 - "Cache & Portfolio Models"
Cohesion: 0.08
Nodes (59): BaseModel, CacheManager, get_portfolio(), get_positions(), get_trade_history(), PortfolioLot, PortfolioSnapshot, PortfolioSummaryResponse (+51 more)

### Community 4 - "Backend Dependencies"
Cohesion: 0.06
Nodes (58): aiohttp, aiosqlite, Alembic, Alpha Vantage Data Source, AssetPrice Schema, asyncpg, BaseProvider (Abstract Class), broadcast_prices Back ground Task (+50 more)

### Community 5 - "Test Fixtures"
Cohesion: 0.06
Nodes (33): event_loop(), Test configuration and fixtures., Create event loop for async tests., Create a fresh database session for each test., Create test user cash., session(), user_cash(), Base (+25 more)

### Community 6 - "Chart Tests"
Cohesion: 0.07
Nodes (11): Tests for chart data endpoints., Verify invalid range query param returns 422 validation error., Verify invalid interval query param returns 422 validation error., Verify TTL values for different resolutions., Test the get_chart_data endpoint with mocked yfinance., Verify all 7 INTERVAL_MAP entries return correct period/interval combos., test_invalid_interval_returns_422(), test_invalid_range_returns_422() (+3 more)

### Community 7 - "Dashboard & Main"
Cohesion: 0.11
Nodes (12): broadcast_prices(), check_orders(), lifespan(), PaperTrade API main application., Background task to fetch and broadcast prices., Background task to check and fill conditional orders., Application lifespan context manager., ConnectionManager (+4 more)

### Community 8 - "Bollinger Bands Indicators"
Cohesion: 0.2
Nodes (2): calcMACD(), calcMACD_EMA()

### Community 9 - "Coverage UI"
Cohesion: 0.29
Nodes (2): getCellValue(), rowComparator()

### Community 10 - "Chart API"
Cohesion: 0.4
Nodes (5): _get_cache_ttl(), get_chart_data(), Chart data endpoints., Get cache TTL based on interval resolution., Get historical OHLC chart data for an asset.      Uses yfinance via an executor

### Community 11 - "Debug Scripts"
Cohesion: 0.4
Nodes (4): Test AAPL as comparison., Test yfinance directly., test_aapl(), test_yfinance_direct()

### Community 12 - "Config"
Cohesion: 0.67
Nodes (3): BaseSettings, get_settings(), Settings

### Community 13 - "Frontend Build"
Cohesion: 1.0
Nodes (3): PaperTrade Frontend Application, Vite Build Tool, Vite Logo (SVG)

### Community 14 - "ESLint Config"
Cohesion: 1.0
Nodes (0): 

### Community 15 - "PostCSS Config"
Cohesion: 1.0
Nodes (0): 

### Community 16 - "Vite Types"
Cohesion: 1.0
Nodes (0): 

### Community 17 - "Test Assertions"
Cohesion: 1.0
Nodes (1): Verify OHLC data is returned with correct shape for a valid symbol.

### Community 18 - "Test Assertions"
Cohesion: 1.0
Nodes (1): Verify 503 when yfinance returns empty DataFrame.

### Community 19 - "Test Assertions"
Cohesion: 1.0
Nodes (1): Verify cached data is returned without calling yfinance again.

### Community 20 - "Test Assertions"
Cohesion: 1.0
Nodes (1): Verify stale cached data is returned when yfinance fails.

### Community 21 - "Test Assertions"
Cohesion: 1.0
Nodes (1): Validate symbol format - alphanumeric with limited special chars.

### Community 22 - "Coverage Assets"
Cohesion: 1.0
Nodes (1): Ensure currency is 3-letter code.

### Community 23 - "Community 23"
Cohesion: 1.0
Nodes (1): Coverage Report Favicon (32x32)

### Community 24 - "Coverage Assets"
Cohesion: 1.0
Nodes (1): Keyboard Shortcuts Toggle Icon

## Knowledge Gaps
- **46 isolated node(s):** `Test yfinance directly.`, `Test AAPL as comparison.`, `Tests for chart data endpoints.`, `Verify all 7 INTERVAL_MAP entries return correct period/interval combos.`, `Verify TTL values for different resolutions.` (+41 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **Thin community `ESLint Config`** (1 nodes): `eslint.config.js`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `PostCSS Config`** (1 nodes): `postcss.config.js`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Vite Types`** (1 nodes): `vite-env.d.ts`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Test Assertions`** (1 nodes): `Verify OHLC data is returned with correct shape for a valid symbol.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Test Assertions`** (1 nodes): `Verify 503 when yfinance returns empty DataFrame.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Test Assertions`** (1 nodes): `Verify cached data is returned without calling yfinance again.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Test Assertions`** (1 nodes): `Verify stale cached data is returned when yfinance fails.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Test Assertions`** (1 nodes): `Validate symbol format - alphanumeric with limited special chars.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Coverage Assets`** (1 nodes): `Ensure currency is 3-letter code.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 23`** (1 nodes): `Coverage Report Favicon (32x32)`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Coverage Assets`** (1 nodes): `Keyboard Shortcuts Toggle Icon`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `PaperTrade API main application.` connect `Dashboard & Main` to `Data Provider Base`, `Cache & Portfolio Models`?**
  _High betweenness centrality (0.171) - this node is a cross-community bridge._
- **Why does `React` connect `Frontend API & App Core` to `Backend Dependencies`?**
  _High betweenness centrality (0.128) - this node is a cross-community bridge._
- **Why does `UserCash` connect `Cache & Portfolio Models` to `Order Execution Service`, `Data Provider Base`, `Test Fixtures`, `Dashboard & Main`?**
  _High betweenness centrality (0.126) - this node is a cross-community bridge._
- **Are the 91 inferred relationships involving `OrderSide` (e.g. with `Tests for order management.` and `Create test user cash.`) actually correct?**
  _`OrderSide` has 91 INFERRED edges - model-reasoned connections that need verification._
- **Are the 78 inferred relationships involving `Order` (e.g. with `Tests for order management.` and `Create test user cash.`) actually correct?**
  _`Order` has 78 INFERRED edges - model-reasoned connections that need verification._
- **Are the 76 inferred relationships involving `TradeFill` (e.g. with `Tests for order management.` and `Create test user cash.`) actually correct?**
  _`TradeFill` has 76 INFERRED edges - model-reasoned connections that need verification._
- **Are the 68 inferred relationships involving `OrderType` (e.g. with `Tests for order management.` and `Create test user cash.`) actually correct?**
  _`OrderType` has 68 INFERRED edges - model-reasoned connections that need verification._