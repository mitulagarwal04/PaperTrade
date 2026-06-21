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
  put: <T>(path: string, body?: unknown) =>
    request<T>(path, { method: "PUT", ...(body !== undefined ? { body: JSON.stringify(body) } : {}) }),
  patch: <T>(path: string, body: unknown) =>
    request<T>(path, { method: "PATCH", body: JSON.stringify(body) }),
  delete: <T>(path: string) =>
    request<T>(path, { method: "DELETE" }),
};

import type { NewsItem, SentimentScore } from "@/lib/types/signals";
import type { RecommendationResponse } from "@/lib/types/advisor";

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

export function getRecommendation(
  symbol: string, force_refresh = false,
): Promise<RecommendationResponse> {
  return api.get(`/api/v1/advisor/${symbol}/recommendation?force_refresh=${force_refresh}`);
}

export interface LlmSettings {
  current: { provider: string; model: string };
  available: Record<string, { primary_model: string; fallback_model: string }>;
}

export function getLlmSettings(): Promise<LlmSettings> {
  return api.get("/api/v1/settings/llm");
}

export function setLlmSettings(provider: string, model: string = ""): Promise<LlmSettings> {
  return api.put("/api/v1/settings/llm", { provider, model });
}

export interface ProviderUsage {
  total: number;
  success: number;
  failure: number;
  rate_limited: number;
  last_request_ago_secs: number | null;
  last_error: string;
  daily_limit: number | null;
  daily_remaining: number | null;
}

export interface ApiUsageResponse {
  providers: Record<string, ProviderUsage>;
}

export function getApiUsage(): Promise<ApiUsageResponse> {
  return api.get("/api/v1/settings/api-usage");
}

export interface AssetConfigItem {
  exchange: string;
  symbol: string;
  name: string;
  asset_type: string;
  currency: string;
  is_active: boolean;
}

export interface AssetConfigList {
  total: number;
  items: AssetConfigItem[];
}

export function getAssetConfig(params: {
  exchange?: string;
  asset_type?: string;
  is_active?: boolean;
  search?: string;
  skip?: number;
  limit?: number;
}): Promise<AssetConfigList> {
  const qs = new URLSearchParams();
  if (params.exchange) qs.set("exchange", params.exchange);
  if (params.asset_type) qs.set("asset_type", params.asset_type);
  if (params.is_active !== undefined) qs.set("is_active", String(params.is_active));
  if (params.search) qs.set("search", params.search);
  if (params.skip !== undefined) qs.set("skip", String(params.skip));
  if (params.limit !== undefined) qs.set("limit", String(params.limit));
  return api.get(`/api/v1/asset-config?${qs}`);
}

export function toggleAssetConfig(entries: { exchange: string; symbol: string; is_active: boolean }[]): Promise<{ updated: number }> {
  return api.patch(`/api/v1/asset-config/toggle`, { entries });
}

export function toggleAssetConfigBatch(params: {
  exchange?: string;
  asset_type?: string;
  is_active: boolean;
}): Promise<{ updated: number }> {
  return api.patch(`/api/v1/asset-config/toggle-batch`, params);
}

export { ApiError };
