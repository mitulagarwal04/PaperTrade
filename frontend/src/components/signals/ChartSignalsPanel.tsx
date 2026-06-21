import { useEffect, useState, useMemo } from "react";
import { Newspaper, MessageCircle, UserCheck, TrendingUp, TrendingDown, Minus, ExternalLink } from "lucide-react";
import { SentimentGauge } from "@/components/signals/SentimentGauge";
import { AdvisorRecommendationCard } from "@/components/signals/AdvisorRecommendationCard";
import { getNews, getSentiment, getSocial, getInsider } from "@/lib/api";
import type { NewsItem, SentimentScore } from "@/lib/types/signals";

interface ChartSignalsPanelProps {
  symbol: string;
}

interface UnifiedSignal {
  id: string;
  type: "news" | "social" | "insider";
  title: string;
  subtitle: string;
  source: string;
  url?: string;
  sentiment: number;
  publishedAt: string;
}

export function ChartSignalsPanel({ symbol }: ChartSignalsPanelProps) {
  const [news, setNews] = useState<NewsItem[]>([]);
  const [sentiment, setSentiment] = useState<SentimentScore | null>(null);
  const [social, setSocial] = useState<any[]>([]);
  const [insider, setInsider] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!symbol) return;
    setLoading(true);
    Promise.all([
      getNews(symbol).catch(() => ({ data: [] })),
      getSentiment(symbol).catch(() => null),
      getSocial(symbol).catch(() => ({ data: [] })),
      getInsider(symbol).catch(() => ({ data: [] })),
    ]).then(([newsRes, sentimentRes, socialRes, insiderRes]) => {
      setNews(newsRes.data ?? []);
      setSentiment(sentimentRes);
      setSocial(socialRes.data ?? []);
      setInsider(insiderRes.data ?? []);
    }).finally(() => setLoading(false));
  }, [symbol]);

  const signals = useMemo<UnifiedSignal[]>(() => {
    const result: UnifiedSignal[] = [];

    news.forEach((item, i) => {
      result.push({
        id: `news-${i}`,
        type: "news",
        title: item.title,
        subtitle: item.source,
        source: item.source,
        url: item.url,
        sentiment: item.sentiment,
        publishedAt: item.publishedAt,
      });
    });

    social.forEach((item, i) => {
      result.push({
        id: `social-${i}`,
        type: "social",
        title: item.title || item.body || "",
        subtitle: item.source || item.subreddit || "",
        source: item.source || "social",
        url: item.url,
        sentiment: item.sentiment ?? 0,
        publishedAt: item.publishedAt || item.created_at || "",
      });
    });

    insider.forEach((item, i) => {
      result.push({
        id: `insider-${i}`,
        type: "insider",
        title: `${item.insider_name} — ${item.transaction_type}`,
        subtitle: `${item.shares?.toLocaleString() ?? "?"} shares @ ${item.price ?? "?"}`,
        source: "SEC Filing",
        sentiment: item.transaction_type === "Buy" ? 50 : -50,
        publishedAt: item.filing_date || item.created_at || "",
      });
    });

    result.sort((a, b) => new Date(b.publishedAt).getTime() - new Date(a.publishedAt).getTime());
    return result;
  }, [news, social, insider]);

  const typeIcon: Record<string, React.ReactNode> = {
    news: <Newspaper className="h-3.5 w-3.5" />,
    social: <MessageCircle className="h-3.5 w-3.5" />,
    insider: <UserCheck className="h-3.5 w-3.5" />,
  };

  const typeLabel: Record<string, string> = {
    news: "News",
    social: "Social",
    insider: "Insider",
  };

  const sentimentIcon = (score: number) => {
    if (score > 20) return <TrendingUp className="h-3 w-3 text-green-500" />;
    if (score < -20) return <TrendingDown className="h-3 w-3 text-red-500" />;
    return <Minus className="h-3 w-3 text-muted" />;
  };

  return (
    <div className="bg-surface-1 border border-border rounded-lg overflow-hidden">
      <div className="px-4 py-3 border-b border-border flex items-center justify-between">
        <h2 className="text-sm font-semibold">Signals</h2>
        <span className="text-xs text-muted">{signals.length} signals</span>
      </div>

      {symbol && (
        <div className="px-4 py-3">
          <AdvisorRecommendationCard symbol={symbol} />
        </div>
      )}

      {loading && (
        <div className="p-4 text-center text-xs text-muted">Loading signals...</div>
      )}

      {!loading && sentiment && (
        <div className="px-4 py-3 border-b border-border-subtle">
          <SentimentGauge symbol={symbol} score={sentiment.score} />
        </div>
      )}

      {!loading && signals.length === 0 && (
        <div className="p-4 text-center text-xs text-muted">No signals found for {symbol}.</div>
      )}

      {!loading && signals.length > 0 && (
        <div className="divide-y divide-border-subtle">
          {signals.map((signal) => (
            <div key={signal.id} className="px-4 py-2.5 hover:bg-surface-2/50 transition-colors">
              <div className="flex items-start gap-2.5">
                <div className="shrink-0 mt-0.5 p-1 rounded bg-surface-3 text-muted">
                  {typeIcon[signal.type]}
                </div>
                <div className="min-w-0 flex-1">
                  <div className="flex items-center gap-1.5 mb-0.5">
                    <span className="text-[10px] font-medium uppercase tracking-wider text-muted">
                      {typeLabel[signal.type]}
                    </span>
                    <span className="text-[10px] text-muted">&middot;</span>
                    <span className="text-[10px] text-muted">
                      {signal.publishedAt
                        ? new Date(signal.publishedAt).toLocaleDateString("en-IN", {
                            day: "numeric",
                            month: "short",
                          })
                        : ""}
                    </span>
                    {sentimentIcon(signal.sentiment)}
                  </div>
                  <p className="text-sm leading-snug">{signal.title}</p>
                  <p className="text-xs text-muted mt-0.5 truncate">{signal.subtitle}</p>
                </div>
                {signal.url && (
                  <a
                    href={signal.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="shrink-0 mt-1 p-1 rounded text-muted hover:text-primary hover:bg-surface-3 transition-colors"
                    onClick={(e) => e.stopPropagation()}
                  >
                    <ExternalLink className="h-3 w-3" />
                  </a>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
