# PaperTrade — Frontend

React/TypeScript SPA for the PaperTrade paper trading platform.

## Stack

- **React 18** with hooks, `useCallback`/`useEffect` patterns
- **TypeScript 5** — strict mode, path aliases (`@/`)
- **Vite 5** — dev server with API proxy (`/api` → `:8000`)
- **TailwindCSS 3** — shadcn-style design tokens
- **lightweight-charts 5** — Canvas-based interactive charts
- **Zustand** — lightweight state (WebSocket price store)
- **TanStack React Query** — server state (chart data, signals, portfolio)
- **React Router 6** — client-side routing
- **Lucide React** — SVG icon set

## Pages

| Route | Component | Description |
|-------|-----------|-------------|
| `/` | `DashboardPage` | Portfolio summary, positions, cash balance |
| `/portfolio` | `PortfolioPage` | Holdings, P&L, performance metrics |
| `/orders` | `OrdersPage` | Open orders, order history, cancel |
| `/assets` | `AssetsPage` | Asset screener with prices & metrics |
| `/chart/:symbol` | `ChartPage` | Interactive chart + indicators + drawings + signals |
| `/signals` | `SignalsPage` | Full-page external signals view |
| `/settings` | `SettingsPage` | Reset portfolio, preferences |

## Chart Features

- Candlestick / Line toggle
- 7 timeframes: 1D, 5D, 1M, 3M, 6M, 1Y, 5Y
- 6 technical indicators: SMA, EMA, RSI, MACD, Bollinger Bands, Volume
- 6 drawing tools: Trendline, Horizontal, Vertical, Ray, Text, Select
- Undo/redo drawing history, localStorage persistence
- Real-time WebSocket aggregation via `useCandleAggregator`

## Development

```bash
npm install
npm run dev        # → localhost:5173
npm run build      # production build
npm run preview    # serve built app
```

Backend must be running on `:8000` for API calls.
