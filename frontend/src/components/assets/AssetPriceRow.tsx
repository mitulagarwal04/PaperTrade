import { useNavigate } from "react-router-dom";
import { usePriceStore } from "@/stores/priceStore";
import { isPriceStale } from "@/lib/constants";
import { cn } from "@/lib/utils";

interface AssetPriceRowProps {
  symbol: string;
  name: string;
  type: string;
  currency: string;
  exchange?: string;
  sector?: string;
}

export function AssetPriceRow({ symbol, name, type, currency: _currency, exchange, sector }: AssetPriceRowProps) {
  const navigate = useNavigate();
  const priceData = usePriceStore((state) => state.prices[symbol]);

  const chartSymbol = exchange === "NSE" && !symbol.endsWith(".NS") ? `${symbol}.NS` : symbol;

  const content = (
    <>
      <div className="flex items-center gap-2 min-w-0">
        <p className={cn("text-sm font-medium truncate", !priceData && "opacity-50")}>
          {symbol}
        </p>
        {exchange && (
          <span className="shrink-0 inline-flex items-center px-1 py-0.5 rounded text-[10px] font-medium bg-surface-3 text-secondary uppercase">
            {exchange}
          </span>
        )}
        {sector && (
          <span className="hidden md:inline shrink-0 text-[11px] text-muted truncate max-w-[120px]">
            {sector}
          </span>
        )}
      </div>
      <p className={cn("text-xs text-muted truncate", !priceData && "opacity-50")}>
        {name} &middot; {type}
      </p>
    </>
  );

  const priceDisplay = priceData ? (
    <div className="flex items-center gap-2">
      <span className={cn("text-sm font-mono tabular-nums", !priceData && "opacity-50")}>
        {new Intl.NumberFormat("en-IN", {
          style: "currency",
          currency: priceData.currency,
          minimumFractionDigits: 2,
          maximumFractionDigits: 2,
        }).format(priceData.price)}
      </span>
      {isPriceStale(priceData.last_updated) === "extended" && (
        <span className="inline-flex items-center px-1.5 py-0.5 rounded text-[11px] font-medium bg-warning-dim text-warning">
          stale
        </span>
      )}
    </div>
  ) : (
    <span className="text-sm text-muted">---</span>
  );

  return (
    <div
      className="flex items-center justify-between px-3 py-2 border-b border-border-subtle group relative cursor-pointer hover:bg-surface-2/50 transition-colors duration-150"
      onClick={() => navigate(`/chart/${chartSymbol}`)}
    >
      <div>{content}</div>
      <div className="flex items-center gap-2">
        {priceDisplay}
        {priceData && isPriceStale(priceData.last_updated) !== "fresh" && (
          <div className="absolute right-0 top-full mt-1 hidden group-hover:block px-2 py-1 rounded text-xs bg-surface-2 text-primary border border-border whitespace-nowrap z-50">
            Last updated: {Math.floor((Date.now() - priceData.last_updated) / 1000)}s ago
          </div>
        )}
      </div>
    </div>
  );
}
