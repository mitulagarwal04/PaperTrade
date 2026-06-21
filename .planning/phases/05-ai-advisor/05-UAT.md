# Phase 5: AI Advisor — UAT Results

**Date:** 2026-06-17
**Status:** PASS — All criteria met

## UAT Criteria & Results

| # | Criterion | Result | Evidence |
|---|-----------|--------|----------|
| 1 | While viewing an asset, user sees AI recommendation (Buy/Sell/Hold) with confidence %, displayed non-intrusively | **PASS** | `AdvisorRecommendationCard` renders bento card with action badge + confidence bar in `ChartSignalsPanel` above signals. Card imported and rendered at top of panel. |
| 2 | Clicking reveals concise explanation with rationale | **PASS** | Card has expandable "Show details" button revealing factor breakdown. LLM-generated 1-2 sentence explanation shown when available. |
| 3 | Recommendations update in near real-time as data arrives | **PASS** | Background task (`compute_all_recommendations`) runs on 5-min cycle, pushes changes via WebSocket (`type: "recommendations"`). Frontend `useWebSocket.ts` handles updates into `advisorStore`. `useRecommendation` hook merges WS data + React Query poll. |
| 4 | User can request detailed reasoning with all factors | **PASS** | Expandable section shows each factor: name, value, signal icon (bullish/bearish/neutral), weight %. See `AdvisorRecommendationCard.tsx` `FactorRow` component. |

## Verification Results

### Backend

| Component | Status | Details |
|-----------|--------|---------|
| AIRecommendation model | PASS | Table `ai_recommendations` with 8 columns (id, symbol, action, confidence, explanation, factors, is_llm_generated, calculated_at) |
| Pydantic schemas | PASS | FactorBreakdown, RecommendationOutput, AdvisorRequest — serialize/deserialize correctly |
| In-memory cache | PASS | `get_cached_rec`, `set_cached_rec`, `invalidate_cached_rec` with 300s TTL |
| Rule engine — RSI | PASS | Calculates correctly (tested with 200-point sample) |
| Rule engine — SMA | PASS | 50/200 period crossover detection working |
| Rule engine — MACD | PASS | Line/signal/histogram/crossover detection working |
| Rule engine — Bollinger | PASS | %B calculation working |
| Rule engine — Volume | PASS | Recent vs prior volume trend working |
| Rule engine — Sentiment | PASS | Reads from DB SentimentScore, classifies bullish/bearish/neutral |
| Rule engine — Insider | PASS | Reads from DB InsiderTrade, classifies net buy/sell |
| Rule engine — Orchestrator | PASS | `compute_recommendation` handles insufficient data (<20 days) → HOLD, confidence=null |
| LLM prompts | PASS | SYSTEM_PROMPT (300 chars) + build_user_message builder generated correct output |
| LangChain LLM service | PASS | Singleton ChatAnthropic with Sonnet→Haiku fallback, error-tolerant |
| AIAdvisorService | PASS | Cache→DB→compute→LLM→persist pipeline. Graceful if no API key |
| API route | PASS | `GET /api/v1/advisor/{symbol}/recommendation` registered, 404 for unknown symbols |
| Background task | PASS | 5-min cycle, hash dedup, cost cap ($5/day), WS broadcast |
| WebSocket push | PASS | `type: "recommendations"` messages broadcast by background task |

### Frontend

| Component | Status | Details |
|-----------|--------|---------|
| TypeScript types | PASS | FactorBreakdown, AdvisorRecommendation, RecommendationResponse — zero type errors |
| API client | PASS | `getRecommendation(symbol, force_refresh?)` added to `api.ts` |
| useRecommendation hook | PASS | React Query with 5-min refetch, WS override, staleTime=60s |
| Zustand store (advisorStore) | PASS | `useAdvisorStore` with `updateRecommendations` + `setRecommendation` |
| WebSocket handler | PASS | Dynamic import of advisorStore on `type: "recommendations"` messages |
| AdvisorConfidence bar | PASS | Green >60, yellow 40-60, red <40. Null-safe for insufficient data |
| AdvisorRecommendationCard | PASS | Bento card with badge, confidence, explanation, expandable factors |
| Chart markers | PASS | Green diamond (BUY), red diamond (SELL), gray circle (HOLD) via `series.setMarkers` |
| TypeScript compilation | PASS | `npx tsc --noEmit` — zero errors |

## Issues Found

**None.** All verifications pass.

## Requirements Coverage

| Req | Description | Status |
|-----|-------------|--------|
| AI-01 | AI buy/sell recommendations with explanations | PASS |
| AI-02 | Non-intrusive advisory UI (sidebar/hover) | PASS — bento card in ChartSignalsPanel |
| AI-03 | Real-time recommendations as data updates | PASS — 5-min cycle + WS push |
| AI-04 | Confidence scores and risk levels | PASS — 0-100% confidence bar |
| AI-05 | Detailed reasoning on demand | PASS — expandable factor breakdown |
