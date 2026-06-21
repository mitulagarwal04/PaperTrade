import { useState } from "react";
import { TrendingUp, TrendingDown, Minus, ChevronDown, ChevronUp, Lightbulb, AlertTriangle } from "lucide-react";
import { cn } from "@/lib/utils";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { AdvisorConfidence } from "@/components/signals/AdvisorConfidence";
import { useRecommendation } from "@/hooks/useRecommendation";
import type { FactorBreakdown } from "@/lib/types/advisor";

interface Props { symbol: string; }

const actionStyles: Record<string, string> = {
  BUY: "bg-green-500/15 text-green-500 border-green-500/30",
  SELL: "bg-red-500/15 text-red-500 border-red-500/30",
  HOLD: "bg-muted text-muted-foreground border-border",
};

const signalIcon: Record<string, React.ReactNode> = {
  bullish: <TrendingUp className="h-3 w-3 text-green-500" />,
  bearish: <TrendingDown className="h-3 w-3 text-red-500" />,
  neutral: <Minus className="h-3 w-3 text-muted" />,
};

function FactorRow({ factor }: { factor: FactorBreakdown }) {
  return (
    <div className="flex items-center justify-between py-1.5 text-xs">
      <div className="flex items-center gap-2">
        {signalIcon[factor.signal]}
        <span className="font-medium">{factor.name}</span>
      </div>
      <div className="flex items-center gap-2 text-muted">
        <span>{factor.value}</span>
        <span className="tabular-nums">{factor.weight}%</span>
      </div>
    </div>
  );
}

export function AdvisorRecommendationCard({ symbol }: Props) {
  const [expanded, setExpanded] = useState(false);
  const { data, isLoading, isError } = useRecommendation(symbol);

  if (isLoading) {
    return (
      <Card className="animate-pulse">
        <CardContent className="p-4">
          <div className="h-4 bg-muted rounded w-1/3 mb-3" />
          <div className="h-2 bg-muted rounded w-full mb-2" />
          <div className="h-3 bg-muted rounded w-2/3" />
        </CardContent>
      </Card>
    );
  }

  if (isError || !data) return null;

  const { action, confidence, explanation, factors, is_llm_generated } = data;
  const insufficientData = confidence === null && factors.length <= 1;

  return (
    <Card className={cn("border-border", insufficientData && "opacity-60")}>
      <CardContent className="p-4 space-y-3">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Lightbulb className="h-4 w-4 text-amber-400" />
            <span className="text-sm font-semibold">AI Advisor</span>
          </div>
          <div className="flex items-center gap-2">
            {insufficientData && (
              <Badge variant="outline" className="text-[10px] px-1.5 py-0">
                <AlertTriangle className="h-3 w-3 mr-1" />
                Insufficient data
              </Badge>
            )}
            {!insufficientData && (
              <Badge className={cn("text-[11px] font-bold px-2.5 border", actionStyles[action])}>
                {action}
              </Badge>
            )}
            {is_llm_generated && (
              <span className="text-[10px] text-muted px-1.5 py-0.5 rounded-full bg-surface-3">AI</span>
            )}
          </div>
        </div>

        {!insufficientData && <AdvisorConfidence confidence={confidence} />}

        {explanation && (
          <p className="text-xs text-secondary leading-relaxed">{explanation}</p>
        )}

        {insufficientData && (
          <p className="text-xs text-muted">Not enough trading history. Need at least 20 trading days of price data.</p>
        )}

        {factors.length > 1 && (
          <>
            <button onClick={() => setExpanded(!expanded)}
              className="flex items-center gap-1 text-xs text-muted hover:text-primary transition-colors cursor-pointer">
              {expanded ? <ChevronUp className="h-3 w-3" /> : <ChevronDown className="h-3 w-3" />}
              {expanded ? "Hide details" : "Show details"}
            </button>
            {expanded && (
              <div className="border-t border-border-subtle pt-2 space-y-0.5">
                {factors.map((f, i) => <FactorRow key={`${f.name}-${i}`} factor={f} />)}
              </div>
            )}
          </>
        )}
      </CardContent>
    </Card>
  );
}
