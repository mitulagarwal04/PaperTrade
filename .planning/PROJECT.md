# PaperTrade

## What This Is

Real-time multi-asset paper trading platform with live prices, order execution, portfolio tracking, charts with technical analysis, external signals, and AI recommendations. Serves as sandbox for future automated trading bot. Supports equities (Nifty 50, S&P 500, NASDAQ), crypto, and commodities (gold, silver). Starting capital 100K INR with live currency conversion. Single-user, Python/FastAPI backend + React/TypeScript frontend.

## Current State

**v1.0 MVP — Shipped 2026-06-21**

- 9 phases complete across 70 days of development
- 24 REST API routes + WebSocket real-time streaming
- 616-asset DB-backed universe with search and pagination
- Full order lifecycle: market, limit, stop loss, take profit with execution simulation
- Portfolio tracking with P&L, win rate, and trade history
- Interactive candlestick/line charts with SMA/EMA/RSI/MACD/BB/Volume indicators
- Drawing tools with undo/redo and localStorage persistence
- External signals: news sentiment (VADER), social media (Reddit/X), SEC/insider trades
- AI recommendations: hybrid rule-based engine + optional LLM explanation
- Dark-mode responsive web UI with WebSocket real-time updates
- ~27K LOC across backend (Python/FastAPI) and frontend (React/TypeScript)

**Known tech debt:**
- Phase 2.5 frontend: npm ci broken (extraneous deps), Toaster not wired, WS backoff stale closure
- No periodic signal refresh
- Nyquist validation not completed across phases
- No VERIFICATION.md for most phase

## Core Value

Realistic trading simulation with accurate real-time prices and AI guidance. Must execute trades correctly and reflect portfolio positions reliably. Everything else secondary.

## Requirements

### Validated

- ✓ Multi-asset real-time market data (stocks, crypto, commodities) — v1.0
- ✓ Real-time price WebSocket streaming — v1.0
- ✓ Provider failover (Yahoo Finance → CoinGecko) — v1.0
- ✓ Stale-while-revalidate caching — v1.0
- ✓ INR base currency with live exchange rate conversion — v1.0
- ✓ Order placement: market, limit, stop loss, take profit — v1.0
- ✓ Order routing (exchange selection + dark pool toggle) — v1.0
- ✓ Portfolio view: holdings, cash balance, P&L, trade history — v1.0
- ✓ Portfolio reset capability — v1.0
- ✓ Interactive price charts with technical indicators — v1.0
- ✓ Drawing tools (trendlines, annotations) — v1.0
- ✓ External signals: news sentiment, social media (X/Twitter, Reddit), SEC/insider trades — v1.0
- ✓ AI buy/sell recommendations with explanations — v1.0
- ✓ Real-time AI recommendation auto-refresh — v1.0
- ✓ Non-intrusive advisory UI (card + chart markers) — v1.0
- ✓ Multi-provider LLM chain with frontend selector — v1.0
- ✓ API usage dashboard (per-provider metrics, daily limits) — v1.0
- ✓ 616-asset DB-backed universe with search — v1.0

### Active

- [ ] Fix Phase 2.5 frontend tech debt (npm ci, Toaster, WS backoff, currency mismatch)
- [ ] Periodic signal auto-refresh background task
- [ ] Screener page listing assets with key metrics
- [ ] Support for sports/prediction markets

### Out of Scope

- Multi-user authentication and accounts (single-user only for v1)
- Paid API integrations (use free APIs first, upgrade post-v1)
- Mobile app (web only)
- Social features (leaderboards, sharing)
- Advanced portfolio optimization (v2)
- Traditional sports betting odds (focus on binary prediction markets)

## Context

User is developing an automated trading bot for real markets. PaperTrade is the testing ground. Stack: Python (FastAPI + PostgreSQL + SQLAlchemy), React/TypeScript (Vite + TailwindCSS + shadcn/ui + lightweight-charts + Zustand + TanStack Query). All data from free public APIs. WebSocket real-time updates every 5 seconds. Starting bankroll 100K INR. 95 commits across 70 days of development.

## Constraints

- Use only free APIs for v1; paid integrations deferred
- Single-user, no auth required
- Real-time data updates every few seconds
- Currency conversion must use live rates
- AI recommendations must include reasoning (interpretability)
- UI must remain uncluttered
- Must support at least equities and crypto reliably; commodities and sports if free data available

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Free APIs first | Validate concept before spending | ✓ Good |
| Backend in Python | User preference, good for AI/ML | ✓ Good |
| DB: PostgreSQL | Relational data, user preference | ✓ Good |
| Frontend: React/TypeScript | Type safety for financial calc, charting ecosystem | ✓ Good |
| Single-user v1 | Simplicity, faster build | ✓ Good |
| Advisory panel UI | Non-cluttered guidance | ✓ Good |
| INR base currency | User location | ✓ Good |
| SEC/insider data | Include if free APIs exist | ✓ Good |
| Chart: lightweight-charts | Canvas perf, trading-specific features | ✓ Good |
| Technical indicators | SMA, EMA, RSI, MACD, BB, Volume | ✓ Good |
| Drawing tools | Trendline, horizontal/vertical, ray, text | ✓ Good |
| Exchange routing | Added via gap closure for TRADE-05 | ✓ Good |
| AI background task | Enabled with startup delay + cost cap | ✓ Good | |

## Evolution

This document evolves at phase transitions and milestone boundaries.

**After each phase transition** (via `/gsd-transition`):
1. Requirements invalidated? → Move to Out of Scope with reason
2. Requirements validated? → Move to Validated with phase reference
3. New requirements emerged? → Add to Active
4. Decisions to log? → Add to Key Decisions
5. "What This Is" still accurate? → Update if drifted

**After each milestone** (via `/gsd-complete-milestone`):
1. Full review of all sections
2. Core Value check — still the right priority?
3. Audit Out of Scope — reasons still valid?
4. Update Context with current state (users, feedback, metrics)

---

*Last updated: 2026-06-21 after v1.0 milestone completion*
