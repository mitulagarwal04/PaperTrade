const BASE_URL = "";

class ApiError extends Error {
  constructor(public status: number, message: string) {
    super(message);
    this.name = "ApiError";
  }
}

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE_URL}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new ApiError(res.status, body.detail || res.statusText);
  }
  return res.json();
}

export const api = {
  get: <T>(path: string) => request<T>(path),
  post: <T>(path: string, body: unknown) =>
    request<T>(path, { method: "POST", body: JSON.stringify(body) }),
  delete: <T>(path: string) =>
    request<T>(path, { method: "DELETE" }),
};

import type { NewsItem, SentimentScore } from "@/lib/types/signals";

export function getNews(symbol: string): Promise<{ symbol: string; count: number; data: NewsItem[] }> {
  return api.get(`/api/v1/signals/${symbol}/news`);
}

export function getSentiment(symbol: string): Promise<SentimentScore> {
  return api.get(`/api/v1/signals/${symbol}/sentiment`);
}

export function getSocial(symbol: string): Promise<{ symbol: string; count: number; data: any[] }> {
  return api.get(`/api/v1/signals/${symbol}/social`);
}

export function getInsider(symbol: string): Promise<{ symbol: string; count: number; data: any[] }> {
  return api.get(`/api/v1/signals/${symbol}/insider`);
}

export { ApiError };
