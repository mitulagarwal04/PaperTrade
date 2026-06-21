import { create } from "zustand";

export interface FactorBreakdown {
  name: string;
  value: string;
  signal: "bullish" | "bearish" | "neutral";
  weight: number;
}

export interface AdvisorRecommendation {
  symbol: string;
  action: "BUY" | "SELL" | "HOLD";
  confidence: number | null;
  explanation: string | null;
  factors: FactorBreakdown[];
  is_llm_generated: boolean;
}

interface AdvisorStore {
  recommendations: Record<string, AdvisorRecommendation>;
  updateRecommendations: (data: Record<string, Omit<AdvisorRecommendation, "symbol">>) => void;
  setRecommendation: (symbol: string, rec: AdvisorRecommendation) => void;
}

export const useAdvisorStore = create<AdvisorStore>()((set) => ({
  recommendations: {},
  updateRecommendations: (data) =>
    set((state) => {
      const updated: Record<string, AdvisorRecommendation> = {};
      for (const [symbol, rec] of Object.entries(data)) {
        updated[symbol] = { ...rec, symbol };
      }
      return { recommendations: { ...state.recommendations, ...updated } };
    }),
  setRecommendation: (symbol, rec) =>
    set((state) => ({
      recommendations: { ...state.recommendations, [symbol]: rec },
    })),
}));
