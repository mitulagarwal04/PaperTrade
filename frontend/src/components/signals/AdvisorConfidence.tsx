import { cn } from "@/lib/utils";

interface AdvisorConfidenceProps {
  confidence: number | null;
}

export function AdvisorConfidence({ confidence }: AdvisorConfidenceProps) {
  if (confidence === null || confidence === undefined) return null;
  const clamped = Math.max(0, Math.min(100, confidence));
  let colorClass = "bg-red-500";
  if (clamped >= 60) colorClass = "bg-green-500";
  else if (clamped >= 40) colorClass = "bg-yellow-500";

  return (
    <div className="w-full">
      <div className="flex justify-between items-center mb-1">
        <span className="text-xs text-muted">Confidence</span>
        <span className="text-xs font-medium">{clamped}%</span>
      </div>
      <div className="w-full h-2 bg-muted rounded-full overflow-hidden">
        <div className={cn("h-full rounded-full transition-all duration-500", colorClass)} style={{ width: `${clamped}%` }} />
      </div>
    </div>
  );
}
