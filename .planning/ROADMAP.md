# PaperTrade Project Roadmap

**Phases:** 6
**Granularity:** standard
**Coverage:** 24/24 requirements mapped ✓

## Phases

- [x] **Phase 1: Data Infrastructure** - Reliable real-time multi-asset market data with caching and fault tolerance.
- [x] **Phase 2: Trading & Portfolio** - Order placement, management, and portfolio tracking.
- [x] **Phase 2.5: Frontend Application** - Full frontend shell: design system, layout, portfolio view, order management, asset prices, WebSocket real-time integration.
- [x] **Phase 3: Charts & Technical Analysis** - Interactive charts with indicators and drawing tools.
- [x] **Phase 4: External Signals** - Integration of news, social media, and insider data.
- [x] **Phase 4.5: Asset Universe & Seed** - 616-asset DB-backed universe replacing 6 hardcoded symbols; search, exchange tabs, server-side pagination.
- [x] **Phase 5: AI Advisor** - AI recommendations with explanations and confidence.

## Phase Details

### Phase 1: Data Infrastructure
**Goal**: The system reliably provides real-time market data across all asset classes, with caching, graceful failure, and normalized formats.
**Depends on**: Nothing
**Requirements**: INFRA-01, INFRA-02, INFRA-03, INFRA-04
**Success Criteria** (what must be TRUE):
  1. User sees live price updates for all supported assets (stocks, crypto, gold/silver, sports) refreshing every few seconds.
  2. All displayed prices and portfolio values are automatically converted to INR using live exchange rates.
  3. When an external data source fails, the system shows the last known data with a "stale" indicator instead of crashing.
  4. The platform initializes quickly and remains responsive despite high-frequency data updates.
**Plans**: TBD

### Phase 2: Trading & Portfolio
**Goal**: Users can place and manage orders, and view their portfolio's performance, composition, and history.
**Depends on**: Phase 1
**Requirements**: TRADE-01, TRADE-02, TRADE-03, TRADE-04, TRADE-05, PORT-01, PORT-02, PORT-03, PORT-04
**Success Criteria** (what must be TRUE):
  1. User can place market, limit, stop loss, and take profit orders, and see them listed under open orders.
  2. User can cancel an open order before it fills.
  3. After an order fills, the user's cash balance, holdings, and overall P&L update instantly and accurately.
  4. User can view a complete trade history with details (date, asset, quantity, price, type) and reset the portfolio to start over.
  5. The portfolio summary shows net worth breakdown and key performance metrics (e.g., total gain/loss, win rate).
**Plans**: TBD
**UI hint**: yes

### Phase 2.5: Frontend Application
**Goal**: Users can view their portfolio, place and manage orders, and see real-time asset prices through a polished dark-mode web UI.
**Depends on**: Phase 1, Phase 2
**Requirements**: UI-01, UI-02, UI-03
**Success Criteria** (what must be TRUE):
  1. User sees dashboard with cash balance, portfolio summary, positions, and performance metrics on load.
  2. User can view open orders, place new orders via side panel, and cancel open orders.
  3. Real-time prices stream via WebSocket and update UI every 5 seconds without page refresh.
  4. Application works on mobile (375px) through desktop (1440px) with appropriate nav patterns.
  5. Stale prices are visually indicated with dimming and tooltip showing last update time.
**Plans**: 6 plans in 3 waves
**UI hint**: yes (this IS the UI phase)

### Phase 3: Charts & Technical Analysis
**Goal**: Users can analyze asset price movements using interactive charts with technical indicators and drawing tools.
**Depends on**: Phase 1
**Requirements**: TA-01, TA-02, TA-03
**Success Criteria** (what must be TRUE):
  1. User can open an interactive candlestick or line chart for any asset, with zoom/pan and real-time updates.
  2. User can add technical indicators (e.g., moving averages, RSI, MACD) to the chart, which update live.
  3. User can draw trendlines, annotations, and other shapes on the chart, and they persist during the session.
  4. User can switch between chart types and customize timeframes.
**Plans**: 5 plans in 5 waves
**UI hint**: yes

Plans:
- [x] 03-01-PLAN.md -- Backend OHLC endpoint + frontend types, candle utils, indicator utils, lightweight-charts install, route registration
- [x] 03-02-PLAN.md -- ChartContainer React wrapper, useChartData/useTimeframe hooks, TimeframeSelector, PriceInfoBar
- [x] 03-03-PLAN.md -- ChartPage composition, ChartSkeleton, useCandleAggregator, AssetPriceRow navigation, loading/error/empty states, real-time WS updates
- [x] 03-04-PLAN.md -- Indicator calculations (SMA/EMA/RSI/MACD/BB/Volume), IndicatorDropdown, IndicatorChip, overlay series management
- [x] 03-05-PLAN.md -- Drawing tools: drawingState (localStorage + undo/redo), DrawingCanvas (SVG overlay), DrawingToolbar, ChartPage integration

### Phase 4: External Signals
**Goal**: The system aggregates and displays external market sentiment and insider information to inform trading.
**Depends on**: Phase 1
**Requirements**: DATA-01, DATA-02, DATA-03
**Success Criteria** (what must be TRUE):
   1. User can view recent news headlines and an aggregated sentiment score (positive/negative/neutral) for any asset.
   2. User can see social media sentiment trends (from X/Twitter and Reddit) for assets, updated regularly.
   3. User can access a list of recent insider trading activities and SEC filings for stocks.
**Plans**: 4 plans in 4 waves

Plans:
- [x] 04-01-PLAN.md -- DB schema: AssetSignal, SentimentScore, InsiderTrade SQLAlchemy models
- [x] 04-02-PLAN.md -- VADER sentiment, news fetcher (NewsAPI + RSS), FastAPI /signals routes
- [x] 04-03-PLAN.md -- Reddit/Twitter/SEC fetchers, signal cache, sync tasks
- [x] 04-04-PLAN.md -- Frontend: SentimentGauge, SignalSidebar, SignalsPage

### Phase 4.5: Asset Universe & Seed
**Goal**: Replace 6 hardcoded symbols with a database-backed universe of 616 assets (Nifty 50, S&P 500, NASDAQ, crypto, commodities). Search, filter, server-side pagination.
**Depends on**: Phase 1
**Plans**: 3 plans in 2 waves + verification fixes

Plans:
- [x] 04.5-01-PLAN.md -- Asset model (composite PK exchange+symbol), seed CSVs, seed_assets.py with yfinance sector enrichment
- [x] 04.5-02-PLAN.md -- Broadcast rewrite (round-robin 200/cycle → 20/cycle, cache-before-fetch, parallel gather with semaphore 3), provider exchange params, assets API routes
- [x] 04.5-03-PLAN.md -- Frontend: cmdk AssetSearch, exchange tabs, server-side pagination, AssetPriceRow with exchange/sector

### Phase 5: AI Advisor
**Goal**: Users receive AI-generated buy/sell recommendations with explanations and confidence levels.
**Depends on**: Phase 3, Phase 4
**Requirements**: AI-01, AI-02, AI-03, AI-04, AI-05
**Success Criteria** (what must be TRUE):
   1. While viewing an asset, the user sees an AI recommendation (Buy/Sell/Hold) with a confidence percentage, displayed non-intrusively (sidebar or hover).
   2. Clicking the recommendation reveals a concise explanation of the rationale (e.g., "Bullish divergence detected").
   3. Recommendations update in near real-time as new data (prices, news, sentiment) arrives.
   4. The user can request detailed reasoning to see all factors contributing to the recommendation.
**Plans**: 4 plans in 4 waves
**UI hint**: yes

Plans:
- [x] 05-01-PLAN.md -- DB model, Pydantic schemas, in-memory cache, rule-based scoring engine (pandas TA indicators)
- [x] 05-02-PLAN.md -- LangChain LLM explanation service, AIAdvisorService orchestrator, FastAPI endpoint
- [x] 05-03-PLAN.md -- Background async task (5-min cycle), WebSocket push, cost cap, change-detection
- [x] 05-04-PLAN.md -- Frontend: bento card, confidence bar, useRecommendation hook, chart markers

## Progress

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. Data Infrastructure | 0/0 | Complete | - |
| 2. Trading & Portfolio | 0/0 | Complete | - |
| 2.5. Frontend Application | 6/6 | Complete | 2026-05-01 |
| 3. Charts & Technical Analysis | 5/5 | Complete | 2026-05-05 |
| 4. External Signals | 4/4 | Complete | 2026-06-16 |
| 4.5. Asset Universe | 3/3 | Complete | 2026-06-17 |
| 5. AI Advisor | 4/4 | Complete | 2026-06-17 |
