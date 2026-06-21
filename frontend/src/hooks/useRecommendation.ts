import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { useAdvisorStore } from "@/stores/advisorStore";
import { useEffect } from "react";
import type { RecommendationResponse } from "@/lib/types/advisor";

export function useRecommendation(symbol: string | undefined) {
  const setRecommendation = useAdvisorStore((s) => s.setRecommendation);
  const wsRec = useAdvisorStore((s) =>
    symbol ? s.recommendations[symbol] : undefined,
  );

  const query = useQuery<RecommendationResponse>({
    queryKey: ["recommendation", symbol],
    queryFn: () => api.get(`/api/v1/advisor/${symbol}/recommendation`),
    enabled: !!symbol,
    staleTime: 60_000,
    refetchInterval: 300_000,
    retry: 1,
  });

  useEffect(() => {
    if (wsRec && symbol) {
      query.refetch();
    }
  }, [wsRec, symbol]);

  return {
    ...query,
    data: wsRec ?? query.data,
  };
}
