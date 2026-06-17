# Phase 5: AI Advisor - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-06-17
**Phase:** 05-ai-advisor
**Areas discussed:** Engine type, Refresh model, TA indicators, Factor weighting, Portfolio context, Display style, Placement, Explanation reveal, Chart annotations, Storage model, Asset scope, Insufficient data

---

## Q-01: Engine Type

| Option | Description | Selected |
|--------|-------------|----------|
| Pure rule-based | Weighted TA + sentiment + insider score. Fast, free, interpretable. | |
| Hybrid: rule-based + LLM explanations | Rule-based score, LLM generates explanation text. Best UX, ~$0.01/rec. | ✓ |
| scikit-learn classifier | Train on historical data. Needs training pipeline. | |

**User's choice:** Hybrid: rule-based + LLM explanations
**Notes:** None

---

## Q-02: Refresh Model

| Option | Description | Selected |
|--------|-------------|----------|
| Periodic background task | Celery computes recs for all assets every 5-15 min. Matches signal sync. | |
| On-demand per page load | Compute when user views asset page. Simpler, slower first load. | |
| Hybrid: periodic + WebSocket push | Background task + push rec via WS to clients. Most real-time. | ✓ |

**User's choice:** Hybrid: periodic + WebSocket push
**Notes:** Wants most real-time approach

---

## Q-03: TA Indicators

| Option | Description | Selected |
|--------|-------------|----------|
| All available indicators | RSI + SMA/EMA + MACD + Bollinger + Volume. Most comprehensive. | ✓ |
| Core subset: RSI + SMA + MACD | Simpler, more battle-tested. | |
| Single indicator strategy | Pick one (e.g., RSI-only). Simplest but less robust. | |

**User's choice:** All available indicators
**Notes:** None

---

## Q-04: Factor Weighting

| Option | Description | Selected |
|--------|-------------|----------|
| Equal: TA 50% + Sentiment 25% + Insider 25% | Balanced. | |
| TA-dominant: TA 70% + Sentiment 20% + Insider 10% | Price action is king. | |
| Adaptive weighting | Weights shift based on signal strength. | ✓ |

**User's choice:** Adaptive weighting
**Notes:** None

---

## Q-05: Portfolio Context

| Option | Description | Selected |
|--------|-------------|----------|
| Portfolio-aware | If holding, bias HOLD. More realistic. | (adaptive) |
| Pure asset analysis only | Always follow market data. | |

**User's choice:** Adaptive — bias toward portfolio-aware but strong signals can override
**Notes:** Custom answer — wants adaptive behavior: default HOLD if holding, but strong signals override

---

## Q-06: Display Style

| Option | Description | Selected |
|--------|-------------|----------|
| Bento card with badge + confidence bar + explanation | Compact, expandable for details. | ✓ |
| SentimentGauge-style bar (reuse) | Minimal, reuses existing pattern. | |
| Badge only on asset row | Least intrusive. | |

**User's choice:** Bento card with badge + confidence bar + explanation
**Notes:** None

---

## Q-07: Placement

| Option | Description | Selected |
|--------|-------------|----------|
| Chart page only — above signals | Rec card at top of ChartSignalsPanel. Focused. | ✓ |
| Chart page + Dashboard widget | Plus 'Top picks today' on dashboard. | |
| Chart page + Dashboard + Asset list badge | Pervasive but risks noise. | |

**User's choice:** Chart page only — above signals
**Notes:** None

---

## Q-08: Explanation Reveal

| Option | Description | Selected |
|--------|-------------|----------|
| Expandable card (click to expand) | Inline factor breakdown. No modal. | ✓ |
| Sheet/slide-out panel | Right-side sheet, more space. | |
| Tooltip on hover | 1-line explanation. | |

**User's choice:** Expandable card (click to expand)
**Notes:** None

---

## Q-09: Chart Annotations

| Option | Description | Selected |
|--------|-------------|----------|
| Add buy/sell markers on chart | Green/red markers at rec timestamps. | ✓ |
| No chart annotations this phase | Keep recs in text panel only. | |

**User's choice:** Add buy/sell markers on chart
**Notes:** None

---

## Q-10: Storage Model

| Option | Description | Selected |
|--------|-------------|----------|
| Persist in DB + memory cache | SQL table + cache. Survives restarts. | ✓ |
| Memory cache only (ephemeral) | Lost on restart. Simpler. | |

**User's choice:** Persist in DB + memory cache
**Notes:** None

---

## Q-11: Asset Scope

| Option | Description | Selected |
|--------|-------------|----------|
| All 616 assets | Full coverage, immediate recs for anything. | ✓ |
| Only actively watched assets | Faster cycle, misses discovery. | |
| User's portfolio + watchlist only | Minimal compute, misses discovery entirely. | |

**User's choice:** All 616 assets
**Notes:** None

---

## Q-12: Insufficient Data

| Option | Description | Selected |
|--------|-------------|----------|
| Show 'Insufficient data' | Neutral HOLD with explanation. | ✓ |
| Default to HOLD with low confidence | Always show confidence %. | |
| Sentiment-only fallback | Use sentiment/insider if TA insufficient. | |

**User's choice:** Show 'Insufficient data' with confidence = N/A
**Notes:** None

## Claude's Discretion

- LLM prompt template design for explanation generation
- Exact factor weight math and adaptive weight formulas
- Threshold values for portfolio-aware override
- WebSocket message format for rec pushes
- Celery task schedule interval
- Chart marker color/style for buy vs sell
- Bento card exact layout and responsive behavior

## Deferred Ideas

- Dashboard "Top Picks" widget — future phase
- Asset list badges on AssetsPage — future phase
- AI rec history / performance tracking — future phase
- Multi-timeframe analysis — future phase
- Custom indicator weight config — future phase
