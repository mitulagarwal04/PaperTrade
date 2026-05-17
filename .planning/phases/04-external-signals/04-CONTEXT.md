# Phase 4: External Signals - Context

**Gathered:** 2026-05-17
**Status:** Ready for planning

<domain>
## Phase Boundary

Display external data signals (news headlines, social media sentiment, SEC insider/institutional filings) that help users understand why an asset is moving. Signals appear in two UI surfaces: a collapsible sidebar on ChartPage and a dedicated full-page Signals page. Sentiment is scored via VADER and visualized as a horizontal gauge. Backend uses hybrid on-demand fetches + periodic Celery polling. Data is persisted in PostgreSQL with an in-memory hot cache for frequently accessed signals.

</domain>

<decisions>
## Implementation Decisions

### UI Integration
- **D-01:** External signals appear in **two places**: a collapsible sidebar inside ChartPage AND a dedicated full-page Signals page. Sidebar for quick context while analyzing a chart; full page for deeper research, search, and filtering.
- **D-02:** Sidebar uses **collapsible accordion sections** — each source (News, Social, Insider) is its own expandable block. User can see multiple sources at once.
- **D-03:** No chart annotations (vertical markers, event flags) in Phase 4. Signals remain in the text sidebar only. Chart annotations deferred to Phase 5 if needed.

### News Aggregation
- **D-04:** Primary news source: **NewsAPI** (100 req/day free tier). Fallback to **RSS feeds** (Yahoo Finance, Reuters, etc.) when NewsAPI rate limit is reached.
- **D-05:** Sidebar displays the **last 5 headlines** (latest at top). A "View all" link forwards to the dedicated Signals page for full history.

### Sentiment Analysis
- **D-06:** Sentiment scored with **VADER** per source (news and social), then **simple-averaged** per-asset. Single combined score per asset, not separate news vs social scores.
- **D-07:** Sentiment visualized as a **horizontal bar gauge** (-100 to +100), color-coded (red → neutral → green).
- **D-08:** Sentiment data is refreshed on a **background interval** (~15 minutes, plus an in-memory cache for rapid reads). On the chart page, the displayed score is served from the hot cache.

### Social Media & Insider Data
- **D-09:** Social media includes **Reddit** (r/wallstreetbets, r/investing, r/stocks, r/crypto) and **X/Twitter** (via developer API, 500k read tweets/month). Both free-tier APIs. *(Deferred to Phase 5: additional platforms like StockTwits, Discord, etc.)*
- **D-10:** Insider trading data scope: **Form 4 filings** (recent activity) plus **Form 13F** (institutional holdings). Include a net buy/sell summary per asset.

### Backend Architecture
- **D-11:** Fetch strategy: **hybrid on-demand + periodic Celery**. On-demand for immediate needs (page load). Celery runs periodic sync (e.g., every 15-30 min) to keep the hot cache warm.
- **D-12:** Storage: **PostgreSQL table for persistence** + **in-memory hot cache** for fast reads. Signal data in DB enables historical analysis and survives restarts; cache is pruned on TTL.

</decisions>

<specifics>
## Specific Ideas

- Sidebar is a React slide-out panel (like existing Sheet component). Accordion powered by Radix UI (already in the project).
- Bar gauge is a thin, stretched SVG or CSS div with a linear gradient. No heavy chart library needed.
- SEC EDGAR data is fetched via SEC.gov JSON/XML endpoints (no API key needed for public filings).
- Reddit data fetched via public JSON endpoints or a PRAW-based async wrapper.
- Twitter/X data fetched via `tweepy` or direct v1/v2 API calls with a developer bearer token.

</specifics>

<canonical_refs>
## Canonical References

### Phase Scope
- `.planning/ROADMAP.md` § Phase 4 goal and success criteria
- `.planning/REQUIREMENTS.md` § DATA-01, DATA-02, DATA-03

### Existing UI Components
- `frontend/src/components/ui/sheet.tsx` — used for sidebar/slide-out
- `frontend/src/components/ui/badge.tsx` — used for sentiment color badge fallback
- `frontend/src/components/portfolio/SummaryCards.tsx` — pattern for card layout

### Existing API & Data
- `backend/app/api/routes/charts.py` — existing chart endpoint pattern
- `backend/app/cache/manager.py` — in-memory cache manager
- `frontend/src/lib/api.ts` — base API client

### Tech Stack (referenced)
- `VADER` / `TextBlob` — sentiment libraries already referenced in tech stack
- `Celery` + `Redis` — already in project's recommended stack
- `PRAW` / `tweepy` — for Reddit / Twitter data fetching

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- **Sidebar/Sheet component** (`frontend/src/components/ui/sheet.tsx`): Already built for mobile navigation; can be reused as the signal sidebar panel.
- **API client** (`frontend/src/lib/api.ts`): Simple `fetch` wrapper. Ready for extending with new signal endpoints.
- **CacheManager** (`backend/app/cache/manager.py`): In-memory dict cache with TTL. Ready for signal data entries.
- **Accordion** (Radix UI `:collapsible` or `Accordion` primitives): Already installed, used for sidebar organization.

### Established Patterns
- FastAPI router registration in `backend/app/main.py` — new route module follows this.
- React + TypeScript + Tailwind + shadcn/ui — all frontend components follow this.
- Dark mode by default — already set in `main.tsx`.

### Integration Points
- **ChartPage** (`frontend/src/pages/ChartPage.tsx`) — add signal sidebar toggle button.
- **App.tsx** — add new `/signals/:ticker?` Route.
- **Backend main.py** — register new signals router alongside `charts_router`.

</code_context>

<deferred>
## Deferred Ideas

1. **More social platforms**: StockTwits, Discord, Facebook, TikTok finance content. Deferred to Phase 5 or a future "Signal Sources" enhancement phase.
2. **Chart annotations**: Vertical markers, event flags, or signal pins directly on the lightweight-charts canvas. Deferred to Phase 5 (AI Advisor) or beyond.
3. **Real-time sentiment streaming**: WebSocket-based live updates. Deferred to a future real-time signals phase.
4. **Signal alerts/notifications**: Push notifications when sentiment flips or a big insider trade happens. Deferred to future.

</deferred>

---

*Phase: 04-external-signals*
*Context gathered: 2026-05-17*
