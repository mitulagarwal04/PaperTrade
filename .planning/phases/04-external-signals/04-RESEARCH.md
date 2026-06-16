# Phase 4: External Signals - Technical Research

**Researched:** 2026-05-17
**Status:** Complete

---

## 1. Data Sources & APIs

### 1.1 NewsAPI

**Free Tier (Developer Plan)**
- **Requests:** 100 requests/day
- **Key required:** Yes (registration required, free)
- **Endpoint:** `GET https://newsapi.org/v2/everything`
- **Request format:**
```
q={ticker/topic}&language=en&sortBy=publishedAt&pageSize=5&apiKey={NEWSAPI_KEY}
```
- **Response format:** JSON with `articles[]` containing `title`, `description`, `url`, `publishedAt`, `source`
- **Rate limit:** 100 req/day free tier can be exhausted quickly with multi-asset polling
- **Fallback needed:** Yes -- RSS feeds for when limit is reached

### 1.2 RSS Feeds (Fallback)
- **No API key needed**
- **Sources:** Yahoo Finance RSS, Google News RSS
- **Yahoo Finance format:** `https://finance.yahoo.com/rss/headline/index?format=txt&query={TICKER}`
- **Parsing:** `feedparser` (Python) or `feedgen` for generation, `xml.etree` for custom parsing
- **Reliability:** Yahoo Finance RSS is stable but may have anti-bot measures
- **Cache strategy:** Aggressive TTL (5-10 min) to reduce fetch frequency

### 1.3 Reddit (Public JSON / RSS)

**No authentication required for public subreddits**
- **Endpoint:** `https://www.reddit.com/r/{subreddit}/.json` (JSON)
- **RSS variant:** `https://www.reddit.com/r/{subreddit}/.rss`
- **Headers required:** `User-Agent` (example: `PaperTrade/1.0`)
- **Rate limits:** ~30 requests/minute, but varies
- **Rate limit headers:** `X-Ratelimit-Remaining`, `X-RateLimit-Used`
- **Example request:**
```bash
curl -H "User-Agent: PaperTrade/1.0" https://www.reddit.com/r/wallstreetbets/.json
```
- **Relevant subreddits:** r/wallstreetbets, r/investing, r/stocks, r/crypto
- **Data per post:** `title`, `selftext` (body), `score`, `num_comments`, `created_utc`

### 1.4 Twitter/X API

**Free Tier (Developer Basic)**
- **Requests:** 500k read tweets/month (free tier is limited; check current policy as of 2026)
- **Key required:** Yes (Developer account + Bearer token)
- **Endpoint (v2):** `GET https://api.twitter.com/2/tweets/search/recent`
- **Request format:**
```
query={ticker ticker$,cashtag}&max_results=10&tweet.fields=created_at,public_metrics
```
- **Headers:** `Authorization: Bearer {BEARER_TOKEN}`
- **Example request:**
```python
import httpx

async def fetch_tweets(ticker: str, bearer_token: str):
    url = "https://api.twitter.com/2/tweets/search/recent"
    params = {"query": f"{ticker} OR ${ticker.lstrip('$')}", "max_results": 10}
    headers = {"Authorization": f"Bearer {bearer_token}"}
    async with httpx.AsyncClient() as client:
        return await client.get(url, headers=headers, params=params)
```
- **Python library:** `tweepy` v4.x supports v1 and v2 API, async via `tweepy.asynchronous`
- **Note:** Free access may be rate-limited or disabled. Have mock/fallback data ready.

### 1.5 SEC EDGAR

**No API key needed**
- **Company search:** `https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={ticker}&type=4&output=atom` (for Form 4)
- **Company search (13F):** `...&type=13F-HR&output=atom`
- **Headers required:** `User-Agent` (name and email required by SEC)
- **Rate limit:** ~10 requests/second (generous)
- **Data per filing:** Filer name, filing type, date, link to XML filing

---

## 2. Sentiment Analysis

### 2.1 VADER (vaderSentiment)
- **Library:** `vaderSentiment` (Python)
- **Input:** Text (headlines, tweets, post titles, post bodies)
- **Output:** `compound` score (-1.0 to 1.0)
- **Mapping to display scale:**
```python
# Map compound score (-1, 1) to display (-100, 100)
score_display = int(compound * 100)
```
- **Aggregate per-asset:** Simple arithmetic mean of all scored items
```python
sentiment = sum(item_scores) / len(item_scores)
```

### 2.2 Simple Averaging Strategy
- Each source (news, Reddit, Twitter) scores independently with VADER
- Combined per-asset = mean(all source scores)
- Handle missing sources gracefully (e.g., if Twitter is unavailable, compute mean of available sources)
- Cache combined score with 15-minute TTL (matching Celery interval)

---

## 3. Backend Architecture

### 3.1 Celery + Redis
- **Already in project stack** (verified in backend dependencies)
- **Task:** `sync_external_signals.delay(ticker)`
- **Schedule:** Every 15 minutes (Phase scope)
- **Fallback:** If Celery not running, API fetches on user request with in-memory cache

### 3.2 PostgreSQL Schema
```sql
CREATE TABLE signal_sources (
    id SERIAL PRIMARY KEY,
    source_name VARCHAR(30) NOT NULL,
    source_type VARCHAR(20) NOT NULL, -- 'news', 'social', 'insider'
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE asset_signals (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(10) NOT NULL,
    source_id INT REFERENCES signal_sources(id),
    title TEXT,
    body TEXT,
    url TEXT,
    sentiment_score NUMERIC(4, 3), -- VADER compound
    published_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT now(),
    updated_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE sentiment_scores (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(10) NOT NULL,
    score NUMERIC(5, 2),       -- -100 to 100
    news_count INT DEFAULT 0,
    social_count INT DEFAULT 0,
    insider_count INT DEFAULT 0,
    calculated_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE insider_trades (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(10) NOT NULL,
    insider_name TEXT,
    relationship TEXT,             -- e.g. 'CEO', 'Director'
    transaction_type VARCHAR(10),  -- 'Buy' or 'Sell'
    shares INT,
    price NUMERIC(12, 2),
    total_value NUMERIC(12, 2),
    filing_date DATE,
    created_at TIMESTAMPTZ DEFAULT now()
);
```

### 3.3 In-Memory Hot Cache
- **Existing:** `backend/app/cache/manager.py` (class `CacheManager`)
- **Extension:** Add `get_signal_sentiment(symbol)` and `set_signal_sentiment(symbol, data)`
- **TTL:** 15 minutes (aligned with Celery sync interval)

---

## 4. Frontend Integration

### 4.1 Sidebar (ChartPage)
- Uses existing `frontend/src/components/ui/sheet.tsx` component
- Trigger button on ChartPage toolbar
- Accordion groups for News / Social / Insider
- Sentiment gauge bar (CSS/SVG, no external lib)

### 4.2 Sentiment Gauge
- **Markup:** HTML `div` with linear gradient background
- **Color zones:**
  - `-100` to `-33`: `text-negative` (red)
  - `-33` to `+33`: `text-muted` (gray)
  - `+33` to `+100`: `text-positive` (green)
- **Width calculation:** `width: ${(score + 100) / 2}%`

---

## 5. Integration Points

| Component | Action |
|-----------|--------|
| `backend/app/main.py` | Register `signals_router` next to `charts_router` |
| `frontend/src/App.tsx` | Add route `element={<SignalsPage />}` |
| `frontend/src/pages/ChartPage.tsx` | Add信号 sidebar toggle button |
| `backend/app/cache/manager.py` | Add signal cache methods |

---

## 6. Risks & Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| NewsAPI 100 req/day limit | Medium | RSS fallback, aggressive server-side caching |
| Twitter/X free tier disabled | Medium | Mock `sentiment = 0` + UI "signal unavailable" state |
| Reddit rate limiting | Low | `User-Agent`, retry with backoff, cache for 15 min |
| SEC EDGAR scraping | Low | XML/Atom feed is public and unrestricted |
| VADER on financial jargon | Low | VADER is trained on social media; results are "good enough" for v1 |

---

## 7. Implementation Order

1. **Backend models & tables** (PostgreSQL schema above)
2. **Sentiment service** (VADER wrapper + per-asset aggregation)
3. **News fetcher** (NewsAPI + RSS fallback)
4. **Social fetchers** (Reddit + Twitter/X)
5. **SEC insider fetcher** (Form 4, 13F filings)
6. **FastAPI endpoints** (signals router, GET/POST)
7. **Celery periodic tasks** (15 min sync)
8. **Frontend sidebar** (Sheet + Accordion)
9. **Sentiment gauge UI**
10. **Integration testing**

## RESEARCH COMPLETE
