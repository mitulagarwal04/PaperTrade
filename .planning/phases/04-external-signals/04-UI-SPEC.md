---
phase: 4
slug: external-signals
status: drafted
shadcn_initialized: true
preset: zinc
created: 2026-05-17
---

# Phase 4 — UI Design Contract

> Visual and interaction contract for the External Signals sidebar and dedicated page.

---

## Design System

| Property | Value | Source |
|----------|-------|--------|
| Tool | shadcn/ui (default, zinc theme) | `components.json` |
| Preset | zinc | Project standard set in Phase 2.5 |
| Component library | Radix UI | shadcn default |
| Icon library | Lucide React | `frontend/components.json` |
| Font | System sans (Tailwind default) | Same as rest of app |
| Dark mode | Always-on (dark class on `<html>`) | Phase 2.5 convention |

---

## Spacing Scale

| Token | Value | Usage |
|-------|-------|-------|
| xs | 4px | Icon gaps, inline padding, badge gap |
| sm | 8px | Compact card padding, compact text spacing |
| md | 12px | Standard card padding |
| lg | 16px | Sidebar section padding, page edge |
| xl | 20px | Major card internal padding, page sections |
| 2xl | 24px | Section margin |
| 3xl | 32px | Page-level section gap |

---

## Typography

| Role | Size | Weight | Line Height |
|------|------|--------|-------------|
| Body | 14px | 400 | 1.5 |
| Label | 12px | 400 | 1.4 |
| Heading | 18px | 600 | 1.2 |
| Display | 24px | 600 | 1.1 |

---

## Color

| Role | Tailwind Token | Hex | Usage |
|------|----------------|-----|-------|
| Dominant (60%) | `bg-background` | `#0B0D10` | Page background, canvas |
| Secondary (30%) | `bg-surface-2` | `#1A1E27` | Sidebar, cards, nav |
| Tertiary (10%) | `bg-surface-3` | `#232833` | Signal card, hover state |
| Accent (Primary) | `text-info` | `#3B82F6` | Links, active tabs, badges |
| Positive | `text-positive` | `#22C55E` | Bullish sentiment, buy, success |
| Negative | `text-negative` | `#EF4444` | Bearish sentiment, sell, delete |
| Warning | `text-warning` | `#F59E0B` | Neutral to mild bearish (sentiment range) |
| Muted | `text-muted` | `#6B7280` | Timestamps, secondary info |
| Foreground | `text-foreground` | `#EDEEF0` | Primary text, headings |
| Destructive | `text-destructive` | `#DC2626` | Critical, destructive actions |

**Accent reserved for:**
- Links (headline titles to external news)
- Active tab indicator on the Signals page
- Sentiment hover/layout ring on the gauge
- Source badges ("News", "Social", "Insider")

**Sentiment Gauge Gradient**:
- `-100` → `text-negative` (`#EF4444`) (darkest red)
- `-50` → blend (red → orange)
- `0` → `text-muted` (`#6B7280`) (neutral grey)
- `+50` → blend (yellow → green)
- `+100` → `text-positive` (`#22C55E`) (bright green)

---

## Visuals

### Focal Point — Signal Sidebar (ChartPage)
The **horizontal sentiment gauge** is the single visual anchor. It spans the top of the sidebar, is color-coded for quick scanning, and immediately conveys the asset's overall sentiment without scrolling.

### Visual Hierarchy
1. **Sentiment gauge** (top) — Only colored element; draws eye first
2. **Section title** (e.g. "News", "Social", "Insider") — Clear typographic hierarchy + accordion toggle
3. **Signal cards** — Source badge + headline/excerpt + timestamp; high information density

### Accessibility
- **Icons**: All icon-only buttons (accordion toggles, close sidebar) have `aria-label` and a tooltip
- **Color**: Sentiment mapped to labels "Bullish" / "Bearish" / "Neutral" in addition to color coding (WCAG-contrast failure safe)

---

## Copywriting Contract

| Element | Copy |
|---------|------|
| Primary CTA | "Refresh Signals" |
| Empty state heading | "No signals yet" |
| Empty state body | "Signals for this asset will appear here as data becomes available." |
| Error state | "Could not load signals: {error}. Signals will update when the connection recovers." |
| Destructive action (Refresh) | "Refresh Signals?" "This will clear the current cache and refetch." |

---

## Registry Safety

| Registry | Blocks Used | Safety Gate |
|----------|-------------|-------------|
| shadcn official | sheet, card, badge, skeleton, separator, dialog | not required |
| N/A |  |  |

---

## Checker Sign-Off

- [x] Dimension 1 Copywriting: PASS
- [x] Dimension 2 Visuals: PASS
- [x] Dimension 3 Color: PASS
- [x] Dimension 4 Typography: PASS
- [x] Dimension 5 Spacing: PASS
- [x] Dimension 6 Registry Safety: PASS

**Approval:** approved 2026-05-17
