# PaperTrade

Real-time multi-asset paper trading platform with interactive charts, technical indicators, external signals, and AI advisory. Sandbox for automated trading bot development.

## Features

- **Multi-asset**: Equities, crypto, commodities — real-time data via provider failover
- **Live prices**: WebSocket streaming (5s updates), Yahoo Finance + CoinGecko providers
- **Stale-while-revalidate**: PG-backed caching returns last known price during outages
- **INR conversion**: Live USD→INR rate from frankfurter.dev, all prices in INR
- **Interactive charts**: Candlestick/line toggle, 7 timeframes (1D–5Y)
- **Technical indicators**: SMA, EMA, RSI, MACD, Bollinger Bands, Volume profile
- **Drawing tools**: Trendlines, horizontal/vertical lines, rays, text annotations, undo/redo
- **External signals**: News sentiment (VADER), social media (X/Twitter, Reddit), SEC/insider trades
- **Order management**: Market, limit, stop loss, take profit orders with portfolio tracking
- **Advisory panel UI**: Non-intrusive signal sidebar per asset

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.11+, FastAPI, SQLAlchemy 2.0, PostgreSQL 15+ |
| Frontend | React 18, TypeScript 5, Vite, TailwindCSS 3, lightweight-charts 5 |
| Data | Yahoo Finance (yfinance), CoinGecko, NewsAPI, SEC EDGAR, Reddit JSON |
| Real-time | WebSocket (FastAPI native), PG-based caching layer |
| Signals | VADER/TextBlob sentiment, Reddit/X scraping, SEC insider filings |
| Testing | pytest + pytest-asyncio (backend), Playwright (frontend) |

## Quick Start

### Backend

```bash
cd backend
pip install -r requirements.txt
cp .env.example .env   # edit DB URL + API keys
alembic upgrade head
uvicorn app.main:app --reload   # → http://localhost:8000/docs
```

### Frontend

```bash
cd frontend
npm install
npm run dev   # → http://localhost:5173 (proxies /api → :8000)
```

## Project Structure

```
backend/
├── app/
│   ├── main.py              # FastAPI app + WebSocket
│   ├── api/                 # REST routes (prices, charts, orders, signals)
│   ├── providers/           # yfinance, coingecko, news, reddit, sec, twitter
│   ├── cache/               # PG stale-while-revalidate
│   ├── websocket/           # Price stream manager
│   └── signals/             # VADER sentiment, sync tasks
└── tests/

frontend/
├── src/
│   ├── pages/               # Dashboard, Portfolio, Orders, Assets, Signals, Chart
│   ├── components/chart/    # ChartContainer, indicators, drawing tools
│   ├── components/portfolio/# Order placement, position, history
│   ├── components/signals/  # SentimentGauge, SignalSidebar
│   ├── hooks/               # useChartData, useTimeframe, useCandleAggregator
│   ├── stores/              # Zustand price store
│   └── lib/                 # API client, utils, constants, indicator calc
└── public/
```

## Design Patterns

- **Provider abstraction**: Swap data sources (Yahoo → CoinGecko) without consumer changes
- **Stale-while-revalidate**: Cache-first, background refresh for resilience
- **Undo/redo**: Drawing state managed as immutable history stack
- **Indicator overlay**: Series created/removed independently from main chart series
- **WebSocket state**: Zustand store updated in-place, React subscribes per-component

## Project Status

| Phase | Status | Key Deliverables |
|-------|--------|------------------|
| 1. Data Infrastructure | ✅ Complete | Multi-provider data, PG caching, INR conversion, WebSocket streaming |
| 2. Trading & Portfolio | ✅ Complete | Order placement, portfolio tracking, trade history |
| 2.5. Frontend Application | ✅ Complete | Dark-mode UI, responsive layout, real-time updates |
| 3. Charts & Technical Analysis | ✅ Complete | Candlestick/line, 7 timeframes, 6 indicators, 6 drawing tools |
| 4. External Signals | ✅ Complete | News, social media, SEC signals, sentiment analysis |
| 5. AI Advisor | ⏳ Not started | ML recommendations with explanations |

## License

MIT
