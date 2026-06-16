import { useState, useEffect } from "react";
import { useParams } from "react-router-dom";
import { SentimentGauge } from "@/components/signals/SentimentGauge";
import { getNews, getSentiment, getSocial, getInsider } from "@/lib/api";
import type { NewsItem, SentimentScore } from "@/lib/types/signals";

export const SignalsPage: React.FC = () => {
  const { ticker } = useParams<{ ticker: string }>();
  const [input, setInput] = useState(ticker || "");
  const [activeSymbol, setActiveSymbol] = useState(ticker || "");
  const [news, setNews] = useState<NewsItem[]>([]);
  const [sentiment, setSentiment] = useState<SentimentScore | null>(null);
  const [social, setSocial] = useState<any[]>([]);
  const [insider, setInsider] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (ticker) {
      setInput(ticker);
      setActiveSymbol(ticker);
    }
  }, [ticker]);

  useEffect(() => {
    if (!activeSymbol) return;
    setLoading(true);

    Promise.all([
      getNews(activeSymbol).catch(() => ({ data: [] })),
      getSentiment(activeSymbol).catch(() => null),
      getSocial(activeSymbol).catch(() => ({ data: [] })),
      getInsider(activeSymbol).catch(() => ({ data: [] })),
    ]).then(([newsRes, sentimentRes, socialRes, insiderRes]) => {
      setNews(newsRes.data ?? []);
      setSentiment(sentimentRes);
      setSocial(socialRes.data ?? []);
      setInsider(insiderRes.data ?? []);
    }).finally(() => setLoading(false));
  }, [activeSymbol]);

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    setActiveSymbol(input.toUpperCase());
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <h1 className="text-2xl font-bold">Signals</h1>

      <form onSubmit={handleSearch} className="flex gap-2">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Enter ticker symbol (e.g. AAPL)"
          className="flex-1 px-3 py-2 rounded-md border border-border bg-surface-1 text-sm focus:outline-none focus:ring-2 ring-info/60"
        />
        <button
          type="submit"
          className="px-4 py-2 rounded-md bg-accent-blue text-white text-sm font-medium hover:opacity-90 transition-opacity cursor-pointer"
        >
          Search
        </button>
      </form>

      {loading && <p className="text-sm text-muted-foreground">Loading signals...</p>}

      {!loading && !activeSymbol && (
        <p className="text-sm text-muted-foreground">Enter a ticker symbol to view signals.</p>
      )}

      {!loading && activeSymbol && (
        <div className="grid gap-6">
          {sentiment && (
            <div className="p-4 rounded-lg border border-border bg-surface-1">
              <h2 className="text-sm font-semibold mb-3">Market Sentiment</h2>
              <SentimentGauge symbol={activeSymbol} score={sentiment.score} />
              <div className="flex gap-4 mt-3 text-xs text-muted-foreground">
                <span>News: {sentiment.newsCount}</span>
                <span>Social: {sentiment.socialCount}</span>
                <span>Insider: {sentiment.insiderCount}</span>
              </div>
            </div>
          )}

          <div className="p-4 rounded-lg border border-border bg-surface-1">
            <h2 className="text-sm font-semibold mb-3">News ({news.length})</h2>
            {news.length === 0 && <p className="text-xs text-muted-foreground">No recent news.</p>}
            <div className="space-y-2">
              {news.map((item, i) => (
                <div key={i} className="p-2 rounded hover:bg-surface-2">
                  <a href={item.url} target="_blank" rel="noopener noreferrer" className="text-sm font-medium hover:underline">
                    {item.title}
                  </a>
                  <div className="flex gap-2 text-xs text-muted-foreground mt-1">
                    <span>{item.source}</span>
                    {item.publishedAt && <span>{new Date(item.publishedAt).toLocaleDateString()}</span>}
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="p-4 rounded-lg border border-border bg-surface-1">
            <h2 className="text-sm font-semibold mb-3">Social ({social.length})</h2>
            {social.length === 0 && <p className="text-xs text-muted-foreground">No social posts found.</p>}
            <div className="space-y-2">
              {social.map((item, i) => (
                <div key={i} className="p-2 rounded hover:bg-surface-2">
                  <p className="text-sm font-medium">{item.title}</p>
                  <span className="text-xs text-muted-foreground">{item.source}</span>
                </div>
              ))}
            </div>
          </div>

          <div className="p-4 rounded-lg border border-border bg-surface-1">
            <h2 className="text-sm font-semibold mb-3">Insider Trades ({insider.length})</h2>
            {insider.length === 0 && <p className="text-xs text-muted-foreground">No insider filings found.</p>}
            <div className="space-y-2">
              {insider.map((item, i) => (
                <div key={i} className="p-2 rounded hover:bg-surface-2">
                  <p className="text-sm font-medium">{item.insider_name}</p>
                  <div className="flex gap-4 text-xs text-muted-foreground">
                    <span>{item.transaction_type}</span>
                    <span>{item.shares} shares</span>
                    <span>@ {item.price}</span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
