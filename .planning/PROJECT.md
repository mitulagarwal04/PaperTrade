# PaperTrade

## What This Is

Real-time multi-asset paper trading platform. Serves as sandbox for future automated trading bot. Supports equities, crypto, commodities, and sports/prediction markets (Polymarket-style). AI advisor uses technical analysis plus news, social media sentiment, and insider/CEO trading signals. Starting capital 100K INR with currency auto-conversion. Single-user for now, designed to scale.

## Core Value

Realistic trading simulation with accurate real-time prices and AI guidance. Must execute trades correctly and reflect portfolio positions reliably. Everything else secondary.

## Requirements

### Validated

- [x] Multi-asset real-time market data (stocks, crypto) — *Phase 1: Data Infrastructure*
- [x] Real-time price WebSocket streaming — *Phase 1: Data Infrastructure*
- [x] Provider failover (Yahoo Finance → CoinGecko) — *Phase 1: Data Infrastructure*
- [x] Stale-while-revalidate caching — *Phase 1: Data Infrastructure*
- [x] INR base currency with live exchange rate conversion — *Phase 1: Data Infrastructure*
- [x] Order placement: market, limit, stop loss, take profit — *Phase 2: Trading & Portfolio*
- [x] Portfolio view: holdings, cash balance, P&L, trade history — *Phase 2: Trading & Portfolio*
- [x] Portfolio reset capability — *Phase 2: Trading & Portfolio*
- [x] Interactive price charts with technical indicators — *Phase 3: Charts*
- [x] Drawing tools (trendlines, annotations) — *Phase 3: Charts*
- [x] External signals: news sentiment, social media (X/Twitter, Reddit), SEC/insider trades — *Phase 4: External Signals*
- [x] AI buy/sell recommendations with explanations — *Phase 5: AI Advisor*
- [x] Non-intrusive advisory UI (sidebar/hover icons) — *Phase 5: AI Advisor*
- [x] Multi-provider LLM chain (OpenCode Zen, NVIDIA, DeepSeek, Anthropic) with frontend selector — *Phase 5+*
- [x] API usage dashboard (per-provider metrics, daily limits, rate-limit tracking) — *Settings page*
- [x] Support for commodities (gold, silver) — *Phase 1+*

### Active

- [ ] Screener page listing assets with key metrics — *(future)*
- [ ] Support for sports/prediction markets — *(future)*

### Out of Scope

- Multi-user authentication and accounts (single-user only for v1)
- Paid API integrations (use free APIs first, upgrade post-v1)
- Mobile app (web only)
- Social features (leaderboards, sharing)
- Advanced portfolio optimization (v2)
- Traditional sports betting odds (focus on binary prediction markets)

## Context

User is developing an automated trading bot for real markets. PaperTrade is the testing ground. Must simulate real market behavior: pricing, latency, order execution. Stack: Python backend (FastAPI + PostgreSQL), React/TypeScript frontend (Vite + TailwindCSS). All data from free public APIs (yfinance, CoinGecko, NewsAPI, SEC EDGAR, Reddit). Real-time target latency: seconds. Starting bankroll 100K INR.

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
| Free APIs first | Validate concept before spending | Done |
| Backend in Python | User preference, good for AI/ML | Done |
| DB: PostgreSQL | Relational data, user preference | Done |
| Frontend: React/TypeScript | Type safety for financial calc, charting ecosystem | Done |
| Single-user v1 | Simplicity, faster build | Done |
| Advisory panel UI | Non-cluttered guidance | Phase 5 |
| INR base currency | User location | Done — Phase 1 |
| SEC/insider data | Include if free APIs exist | Done — Phase 4 |
| Chart: lightweight-charts | Canvas perf, trading-specific features | Done — Phase 3 |
| Technical indicators | SMA, EMA, RSI, MACD, BB, Volume | Done — Phase 3 |
| Drawing tools | Trendline, horizontal/vertical, ray, text | Done — Phase 3 |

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

*Last updated: 2026-06-17 after Phase 4 completion and bug-fix pass*
