# Phase 5: AI Advisor - Context

**Gathered:** 2026-06-17
**Status:** Ready for planning

<domain>
## Phase Boundary

AI buy/sell/hold recommendations per asset with confidence scores, explanations, and near real-time updates. Combines technical indicators (RSI, SMA/EMA, MACD, Bollinger Bands, Volume) with external signals (news sentiment, social sentiment, insider trading) into a weighted recommendation. LLM generates natural-language explanations from the factor breakdown. Recommendations appear as a bento card at the top of ChartSignalsPanel, with expandable factor details and buy/sell markers on the price chart.

Covers requirements AI-01, AI-02, AI-03, AI-04, AI-05.
</domain>

<decisions>
## Implementation Decisions

### Recommendation Engine
- **D-01 (engine type):** Hybrid — **rule-based scoring + LLM explanation generation**. The recommendation (BUY/SELL/HOLD) and confidence score are computed via a weighted Python rule engine combining TA indicators, sentiment, and insider data. An LLM (Claude API) generates the natural-language explanation text from the factor breakdown, giving best-in-class UX. Rule-based core is free/interpretable; LLM cost is ~$0.01 per explanation.
- **D-02 (refresh model):** **Periodic background task + WebSocket push**. A Celery task computes recommendations for all 616 assets on a cycle. When a recommendation changes, the new rec is pushed via the existing WebSocket to all connected clients. This matches the Phase 4 signal sync pattern while adding real-time push for immediate UI updates.

### Input Factors & Scoring
- **D-03 (TA indicators):** **All available indicators** — RSI, SMA/EMA crossovers, MACD, Bollinger Bands, Volume. Each contributes a sub-score that feeds into the composite recommendation. Backend port of frontend indicator calculations using Python/pandas.
- **D-04 (external factor weighting):** **Adaptive weighting**. Weights shift based on signal strength. If sentiment is extreme (e.g., VADER score > 0.8), sentiment weight increases. If insider buying is heavy, insider weight increases. Baseline weights: TA ~50%, sentiment ~25%, insider ~25%.
- **D-05 (portfolio context):** **Adaptive portfolio awareness**. Default to HOLD if user already holds a position. If AI signals are strong (confidence > threshold), override portfolio bias and follow the signal direction. Threshold determined during implementation.

### UI & Placement
- **D-06 (display style):** **Bento card** with BUY/SELL/HOLD badge, confidence percentage, mini confidence bar, and 1-line explanation. Expandable inline for full factor breakdown.
- **D-07 (placement):** **Chart page only — above signals**. Recommendation card renders at the top of ChartSignalsPanel, before the news/social/insider feed. User sees rec when analyzing an asset's chart.
- **D-08 (explanation reveal):** **Expandable card** — click to expand inline showing factor breakdown (e.g., RSI: 32 → bullish, Sentiment: +45 → bullish, MACD: crossover → bullish). No modal, no navigation.
- **D-09 (chart annotations):** **Add buy/sell markers on the chart**. Green/red vertical markers on the TradingView Lightweight Chart at recommendation timestamps, so the user sees recs in price-context.

### Data & Storage
- **D-10 (storage model):** **Persist in PostgreSQL + in-memory cache**. New `AIRecommendation` table. Periodic Celery task writes recs. In-memory cache for fast reads. Survives restarts, enables rec history and backtesting.
- **D-11 (asset scope):** **All 616 assets**. Background task computes recommendations for every seed asset. Full coverage — user can view rec for any asset immediately.

### Edge Cases
- **D-12 (insufficient data):** **Show 'Insufficient data' with confidence = N/A**. Neutral HOLD recommendation with 'Not enough trading history' explanation. No fake confidence score.

### Claude's Discretion
- LLM prompt template design for explanation generation
- Exact factor weight math and adaptive weight formulas
- Threshold values for portfolio-aware override
- WebSocket message format for rec pushes
- Celery task schedule interval
- Chart marker color/style for buy vs sell
- Bento card exact layout and responsive behavior
</decisions>

<canonical_refs>
## Canonical References

### Requirements & Scope
- `.planning/ROADMAP.md` § Phase 5 goal and success criteria
- `.planning/REQUIREMENTS.md` § AI-01 through AI-05

### Existing Signals Infrastructure
- `backend/app/models/signal.py` — AssetSignal, SentimentScore, InsiderTrade models (reference for AIRecommendation model)
- `backend/app/tasks/signals.py` — `sync_symbol_signals()` pattern (template for AI advisor sync task)
- `backend/app/api/routes/signals.py` — Signal endpoints (pattern for recommendation endpoint)
- `backend/app/cache/signal_cache.py` — In-memory signal cache pattern
- `backend/app/services/sentiment.py` — VADER scoring (one input factor)

### Chart & Price Data
- `backend/app/api/routes/charts.py` — OHLCV data endpoint (source for TA indicator calc)
- `frontend/src/components/chart/indicators/` — Frontend indicator calculations (port to Python/pandas)

### UI Components & Patterns
- `frontend/src/components/signals/SentimentGauge.tsx` — Reference pattern for confidence display
- `frontend/src/components/signals/ChartSignalsPanel.tsx` — Integration point (add rec card above signals)
- `frontend/src/pages/ChartPage.tsx` — Host page for rec card and chart markers
- `frontend/src/stores/priceStore.ts` — Zustand pattern for real-time state
- `frontend/src/hooks/useWebSocket.ts` — WebSocket hook for rec push messages

### State Management
- `frontend/src/lib/api.ts` — API client pattern
- `frontend/src/hooks/usePortfolio.ts` — Portfolio data for portfolio-aware recs
</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- **SentimentGauge** — Horizontal bar component, reusable as confidence bar for recommendation
- **ChartSignalsPanel Promise.all pattern** — Add `getRecommendation()` to existing parallel fetch
- **sync_symbol_signals task** — Template for `sync_symbol_recommendation` Celery task
- **In-memory signal cache** — Reuse pattern for recommendation cache
- **useWebSocket hook** — Extend message handling for recommendation push events
- **usePriceStore** — Selective subscription pattern for reactive rec updates
- **PriceInfoBar / badges** — Styling patterns for the bento card

### Established Patterns
- FastAPI router at `/api/v1/*` with Pydantic validation
- Celery background tasks for periodic data refresh
- React Query hooks with staleTime/refetchInterval for server state
- Zustand stores for real-time data (priceStore pattern)
- Expandable card pattern (exists in UI component library)

### Integration Points
- `backend/app/main.py` — Register recommendation router, register Celery task
- `backend/app/api/routes/signals.py` — Add `GET /signals/{symbol}/recommendation`
- `backend/app/models/signal.py` — Add `AIRecommendation` model
- `backend/app/tasks/` — New `ai_advisor.py` task module
- `backend/app/services/` — New `ai_advisor.py` service (rule engine + LLM)
- `frontend/src/components/signals/ChartSignalsPanel.tsx` — Add rec card at top
- `frontend/src/pages/ChartPage.tsx` — Add chart markers for buy/sell signals
- `frontend/src/hooks/` — New `useRecommendation.ts` hook
- `frontend/src/lib/api.ts` — Add `getRecommendation()` function
- `frontend/src/stores/` — New or extended store for recommendation state
</code_context>

<specifics>
## Specific Ideas

1. LLM prompt should receive structured factor data (RSI: 32, Sentiment: +45, MACD: bullish crossover) and generate 1-2 sentence explanation. No free-form analysis.
2. Recommendation card should use the same dark-theme styling as the chart page — no light card on dark background.
3. Chart markers: small triangle/diamond above/below candle at rec timestamp. Green for BUY, red for SELL, gray for HOLD.
4. WebSocket message format: `{ type: "recommendation", data: { "AAPL": { action: "BUY", confidence: 72, explanation: "..." } } }` — same pattern as price messages.
</specifics>

<deferred>
## Deferred Ideas

- Dashboard "Top Picks" widget — future phase
- Asset list badges on AssetsPage — future phase
- AI rec history / performance tracking (did the AI call it right?) — future phase
- Multi-timeframe analysis (rec based on daily + weekly + monthly) — future phase
- Custom indicator weight config (let user tune their own strategy) — future phase

None — discussion stayed within phase scope.
</deferred>

---

*Phase: 05-ai-advisor*
*Context gathered: 2026-06-17*
