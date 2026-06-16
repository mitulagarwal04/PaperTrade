export interface NewsItem {
  title: string;
  url: string;
  publishedAt: string;
  source: string;
  sentiment: number;
}

export interface SentimentScore {
  symbol: string;
  score: number;
  newsCount: number;
  socialCount: number;
  insiderCount: number;
  calculatedAt: string;
}

export interface Signal {
  id: number;
  type: "news" | "social" | "insider";
  source: string;
  title: string;
  body?: string;
  url?: string;
  sentiment: number;
  publishedAt: string;
}
