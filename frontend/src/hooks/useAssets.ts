import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";

export interface Asset {
  symbol: string;
  name: string;
  type: string;
  currency: string;
  exchange: string;
  sector?: string;
  industry?: string;
}

export function useAssets(page = 1, limit = 100, exchange?: string) {
  const skip = (page - 1) * limit;
  const params = new URLSearchParams({ skip: String(skip), limit: String(limit) });
  if (exchange && exchange !== "All") params.set("exchange", exchange);

  return useQuery({
    queryKey: ["assets", page, limit, exchange],
    queryFn: () => api.get(`/api/v1/assets?${params}`),
    staleTime: 60_000,
  });
}

export function useAssetSearch(query: string) {
  return useQuery({
    queryKey: ["assets", "search", query],
    queryFn: () => api.get(`/api/v1/assets/search?q=${encodeURIComponent(query)}`),
    enabled: query.length >= 2,
    staleTime: 30_000,
  });
}

export function useAsset(exchange: string, symbol: string) {
  return useQuery({
    queryKey: ["assets", exchange, symbol],
    queryFn: () => api.get(`/api/v1/assets/${exchange}/${symbol}`),
    enabled: !!exchange && !!symbol,
    staleTime: 60_000,
  });
}
