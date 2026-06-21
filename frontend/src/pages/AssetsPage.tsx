import { useState } from "react";
import { Search } from "lucide-react";
import { useAssets, useAssetSearch, Asset } from "@/hooks/useAssets";
import { AssetPriceRow } from "@/components/assets/AssetPriceRow";
import { TableSkeleton } from "@/components/shared/LoadingSkeleton";
import { ErrorBanner } from "@/components/shared/ErrorBanner";

const EXCHANGES = ["All", "NSE", "NYSE", "NASDAQ", "CRYPTO", "COMMODITY"] as const;

export default function AssetsPage() {
  const [exchange, setExchange] = useState<string>("All");
  const [page, setPage] = useState(1);
  const [searchQuery, setSearchQuery] = useState("");
  const limit = 100;

  const { data, isPending, isError, error, refetch } = useAssets(page, limit, exchange);
  const { data: searchData, isPending: searchLoading } = useAssetSearch(searchQuery);
  const isSearchActive = searchQuery.length >= 2;

  const assets: Asset[] = isSearchActive
    ? ((searchData as { items?: Asset[] })?.items ?? [])
    : ((data as { items?: Asset[] })?.items ?? []);
  const total = isSearchActive
    ? ((searchData as { total?: number })?.total ?? 0)
    : ((data as { total?: number })?.total ?? 0);

  return (
    <div className="space-y-6">
      <h1 className="text-xl font-semibold">Assets</h1>

      <div className="relative">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted pointer-events-none" />
        <input
          type="text"
          value={searchQuery}
          onChange={(e) => { setSearchQuery(e.target.value); setPage(1); }}
          placeholder="Search by symbol or name..."
          className="w-full pl-9 pr-3 py-2 text-sm rounded-md border border-border bg-surface-3 placeholder:text-muted focus:outline-none focus:ring-2 focus:ring-primary/40 transition-shadow"
        />
      </div>

      <div className="flex gap-1 flex-wrap">
        {EXCHANGES.map((ex) => (
          <button
            key={ex}
            type="button"
            onClick={() => { setExchange(ex); setPage(1); }}
            className={`px-3 py-1.5 text-sm rounded-md transition-colors cursor-pointer ${
              exchange === ex ? "bg-primary text-primary-foreground" : "bg-surface-3 text-secondary hover:bg-surface-2"
            }`}
          >
            {ex}
          </button>
        ))}
      </div>

      <div className="bg-surface-1 border border-border rounded-lg overflow-hidden">
        {isSearchActive && searchLoading && <TableSkeleton rows={6} columns={2} />}
        {!isSearchActive && isPending && <TableSkeleton rows={6} columns={2} />}
        {!isSearchActive && isError && (
          <ErrorBanner
            message={error?.message || "Could not load assets"}
            onRetry={() => refetch()}
          />
        )}
        {!isPending && !isError && assets.length === 0 && (
          <div className="text-center py-16">
            <p className="text-sm text-secondary">No {isSearchActive ? "matching" : exchange === "All" ? "" : exchange + " "}assets tracked</p>
          </div>
        )}
        {assets.length > 0 && assets.map((asset: Asset) => (
          <AssetPriceRow
            key={`${asset.exchange}:${asset.symbol}`}
            symbol={asset.symbol}
            name={asset.name}
            type={asset.type}
            currency={asset.currency}
            exchange={asset.exchange}
            sector={asset.sector}
          />
        ))}
      </div>

      <div className="flex items-center justify-between text-sm text-secondary">
        <span>Page {page} ({assets.length} of {total} {isSearchActive ? "matches" : "assets"})</span>
        <div className="flex gap-2">
          <button
            type="button"
            onClick={() => setPage((p) => Math.max(1, p - 1))}
            disabled={page <= 1}
            className="px-3 py-1 rounded border border-border disabled:opacity-40 cursor-pointer disabled:cursor-not-allowed"
          >
            Prev
          </button>
          <button
            type="button"
            onClick={() => setPage((p) => p + 1)}
            disabled={page * limit >= total}
            className="px-3 py-1 rounded border border-border disabled:opacity-40 cursor-pointer disabled:cursor-not-allowed"
          >
            Next
          </button>
        </div>
      </div>
    </div>
  );
}
