import { useEffect, useState } from "react";
import {
  Sheet,
  SheetContent,
  SheetHeader,
  SheetTitle,
} from "@/components/ui/sheet";
import { SentimentGauge } from "@/components/signals/SentimentGauge";
import { getNews, getSentiment, getSocial, getInsider } from "@/lib/api";
import type { NewsItem, SentimentScore } from "@/lib/types/signals";

interface SignalSidebarProps {
  symbol: string;
  open: boolean;
  onOpenChange: (open: boolean) => void;
}

export const SignalSidebar: React.FC<SignalSidebarProps> = ({ symbol, open, onOpenChange }) => {
  const [news, setNews] = useState<NewsItem[]>([]);
  const [sentiment, setSentiment] = useState<SentimentScore | null>(null);
  const [social, setSocial] = useState<any[]>([]);
  const [insider, setInsider] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!open || !symbol) return;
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
  }, [symbol, open]);

  return (
    <Sheet open={open} onOpenChange={onOpenChange}>
      <SheetContent side="right" className="w-80 sm:w-96 overflow-y-auto bg-surface-1 border-l border-border text-primary">
        <SheetHeader>
          <SheetTitle>Signals — {symbol}</SheetTitle>
        </SheetHeader>

        <div className="space-y-6 mt-6">
          {sentiment && (
            <section>
              <h3 className="text-sm font-semibold mb-2">Market Sentiment</h3>
              <SentimentGauge symbol={symbol} score={sentiment.score} />
            </section>
          )}

          <section>
            <h3 className="text-sm font-semibold mb-2">News</h3>
            {loading && <p className="text-xs text-muted-foreground">Loading...</p>}
            {!loading && news.length === 0 && (
              <p className="text-xs text-muted-foreground">No recent news.</p>
            )}
            <div className="space-y-2">
              {news.map((item, i) => (
                <div key={i} className="text-xs border-b border-border pb-1">
                  <a href={item.url} target="_blank" rel="noopener noreferrer" className="font-medium hover:underline">
                    {item.title}
                  </a>
                  <span className="text-muted-foreground ml-1">({item.source})</span>
                </div>
              ))}
            </div>
          </section>

          <section>
            <h3 className="text-sm font-semibold mb-2">Social</h3>
            {!loading && social.length === 0 && (
              <p className="text-xs text-muted-foreground">No social posts found.</p>
            )}
            <div className="space-y-2">
              {social.map((item, i) => (
                <div key={i} className="text-xs border-b border-border pb-1">
                  <p className="font-medium">{item.title}</p>
                  <span className="text-muted-foreground">{item.source}</span>
                </div>
              ))}
            </div>
          </section>

          <section>
            <h3 className="text-sm font-semibold mb-2">Insider Trades</h3>
            {!loading && insider.length === 0 && (
              <p className="text-xs text-muted-foreground">No insider filings found.</p>
            )}
            <div className="space-y-2">
              {insider.map((item, i) => (
                <div key={i} className="text-xs border-b border-border pb-1">
                  <p className="font-medium">{item.insider_name} — {item.transaction_type}</p>
                  <span className="text-muted-foreground">
                    {item.shares} shares @ {item.price}
                  </span>
                </div>
              ))}
            </div>
          </section>
        </div>
      </SheetContent>
    </Sheet>
  );
};
