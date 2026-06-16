import { cn } from "@/lib/utils";

interface SentimentGaugeProps {
  symbol: string;
  score: number;
}

export const SentimentGauge: React.FC<SentimentGaugeProps> = ({ symbol, score }) => {
  const clamped = Math.max(-100, Math.min(100, score));
  const widthPercent = (clamped + 100) / 2;

  let colorClass = "bg-muted";
  let label = "Neutral";
  if (clamped < -33) { colorClass = "bg-red-500"; label = "Bearish"; }
  else if (clamped > 33) { colorClass = "bg-green-500"; label = "Bullish"; }

  return (
    <div className="w-full">
      <div className="flex justify-between items-center mb-1">
        <span className="text-sm font-medium">{symbol}</span>
        <span className="text-xs text-muted-foreground">{label} ({clamped})</span>
      </div>
      <div className="w-full h-3 bg-muted rounded-full overflow-hidden">
        <div className={cn("h-full rounded-full transition-all duration-500", colorClass)} style={{ width: `${widthPercent}%` }} />
      </div>
    </div>
  );
};
