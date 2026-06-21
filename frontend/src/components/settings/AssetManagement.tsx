import { useState, useCallback, useEffect } from "react";
import { Search, ToggleLeft, ToggleRight, RotateCcw } from "lucide-react";
import {
  getAssetConfig,
  toggleAssetConfig,
  toggleAssetConfigBatch,
  type AssetConfigItem,
} from "@/lib/api";
import { useAssetConfigMutations } from "@/hooks/useAssetConfig";
import { ErrorBanner } from "@/components/shared/ErrorBanner";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogDescription,
  DialogFooter,
} from "@/components/ui/dialog";

const FILTERS = [
  { label: "All", exchange: "", asset_type: "" },
  { label: "NSE", exchange: "NSE", asset_type: "" },
  { label: "NASDAQ", exchange: "NASDAQ", asset_type: "" },
  { label: "NYSE", exchange: "NYSE", asset_type: "" },
  { label: "Crypto", exchange: "", asset_type: "crypto" },
  { label: "Commodities", exchange: "", asset_type: "commodity" },
] as const;

export function AssetManagement() {
  const [search, setSearch] = useState("");
  const [filter, setFilter] = useState<string>("");
  const [typeFilter, setTypeFilter] = useState<string>("");
  const [data, setData] = useState<{ total: number; items: AssetConfigItem[] } | null>(null);
  const [loading, setLoading] = useState(true);
  const [toggling, setToggling] = useState<Set<string>>(new Set());
  const [error, setError] = useState<string | null>(null);
  const [showEnableConfirm, setShowEnableConfirm] = useState(false);
  const { invalidate } = useAssetConfigMutations();

  const fetch = useCallback(async (ex: string, at: string, q: string) => {
    setLoading(true);
    setError(null);
    try {
      const result = await getAssetConfig({
        exchange: ex || undefined,
        asset_type: at || undefined,
        search: q || undefined,
        limit: 1000,
      });
      setData(result);
    } catch {
      setError("Failed to load assets");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetch(filter, typeFilter, search);
  }, [filter, typeFilter, search, fetch]);

  const handleFilter = (ex: string, at: string) => {
    setFilter(ex);
    setTypeFilter(at);
  };

  const handleSearch = (q: string) => {
    setSearch(q);
  };

  const handleToggle = async (entry: AssetConfigItem) => {
    const key = `${entry.exchange}:${entry.symbol}`;
    setToggling((prev) => new Set(prev).add(key));
    setError(null);
    try {
      await toggleAssetConfig([
        { exchange: entry.exchange, symbol: entry.symbol, is_active: !entry.is_active },
      ]);
      await fetch(filter, typeFilter, search);
      invalidate();
    } catch {
      setError("Failed to toggle asset");
    } finally {
      setToggling((prev) => {
        const next = new Set(prev);
        next.delete(key);
        return next;
      });
    }
  };

  const handleBatchToggle = async (active: boolean) => {
    setError(null);
    try {
      await toggleAssetConfigBatch({
        exchange: filter || undefined,
        asset_type: typeFilter || undefined,
        is_active: active,
      });
      await fetch(filter, typeFilter, search);
      invalidate();
    } catch {
      setError("Failed to update assets");
    }
  };

  const pendingEnable = data?.items.filter((i) => !i.is_active).length ?? 0;

  const activeCount = data?.items.filter((i) => i.is_active).length ?? 0;

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-sm text-secondary">
            {data?.total ?? 0} assets &middot; {activeCount} active
          </p>
        </div>
        <div className="flex gap-2">
          <button
            type="button"
            onClick={() => setShowEnableConfirm(true)}
            className="text-xs px-2 py-1 rounded border border-border text-secondary hover:text-primary cursor-pointer transition-colors"
          >
            Enable All
          </button>
          <button
            type="button"
            onClick={() => handleBatchToggle(false)}
            className="text-xs px-2 py-1 rounded border border-border text-secondary hover:text-primary cursor-pointer transition-colors"
          >
            Disable All
          </button>
          <button
            type="button"
            onClick={() => { setSearch(""); setFilter(""); setTypeFilter(""); }}
            className="text-xs px-2 py-1 rounded border border-border text-secondary hover:text-primary cursor-pointer transition-colors"
            title="Reset filters"
          >
            <RotateCcw className="h-3.5 w-3.5" />
          </button>
        </div>
      </div>

      {error && <ErrorBanner message={error} onDismiss={() => setError(null)} />}

      <div className="relative">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted pointer-events-none" />
        <input
          type="text"
          value={search}
          onChange={(e) => handleSearch(e.target.value)}
          placeholder="Filter by symbol or name..."
          className="w-full pl-9 pr-3 py-2 text-sm rounded-md border border-border bg-surface-3 placeholder:text-muted focus:outline-none focus:ring-2 focus:ring-primary/40 transition-shadow"
        />
      </div>

      <div className="flex gap-1 flex-wrap">
        {FILTERS.map((f) => (
          <button
            key={f.label}
            type="button"
            onClick={() => handleFilter(f.exchange, f.asset_type)}
            className={`px-3 py-1.5 text-sm rounded-md transition-colors cursor-pointer ${
              filter === f.exchange && typeFilter === f.asset_type
                ? "bg-primary text-primary-foreground"
                : "bg-surface-3 text-secondary hover:bg-surface-2"
            }`}
          >
            {f.label}
          </button>
        ))}
      </div>

      <div className="bg-surface-1 border border-border rounded-lg overflow-hidden max-h-96 overflow-y-auto">
        {loading && !data && (
          <div className="text-center py-8 text-sm text-secondary">Loading...</div>
        )}
        {!loading && data && data.items.length === 0 && (
          <div className="text-center py-8 text-sm text-secondary">No assets found</div>
        )}
        {data && data.items.map((entry) => {
          const key = `${entry.exchange}:${entry.symbol}`;
          const isToggling = toggling.has(key);
          return (
            <div
              key={key}
              className="flex items-center justify-between px-3 py-2 border-b border-border-subtle last:border-0 hover:bg-surface-2/50 transition-colors"
            >
              <div className="flex items-center gap-2 min-w-0">
                <span className="text-sm font-medium truncate">{entry.symbol}</span>
                <span className="shrink-0 inline-flex items-center px-1 py-0.5 rounded text-[10px] font-medium bg-surface-3 text-secondary uppercase">
                  {entry.exchange}
                </span>
                <span className="text-xs text-muted truncate hidden md:inline max-w-[200px]">
                  {entry.name}
                </span>
                <span className="text-[10px] text-muted uppercase">{entry.asset_type}</span>
              </div>
              <button
                type="button"
                onClick={() => handleToggle(entry)}
                disabled={isToggling}
                className={`shrink-0 cursor-pointer transition-opacity disabled:opacity-50 ${
                  entry.is_active ? "text-primary" : "text-muted hover:text-primary"
                }`}
                title={entry.is_active ? "Disable" : "Enable"}
              >
                {isToggling ? (
                  <span className="text-xs text-muted">...</span>
                ) : entry.is_active ? (
                  <ToggleRight className="h-5 w-5" />
                ) : (
                  <ToggleLeft className="h-5 w-5" />
                )}
              </button>
            </div>
          );
        })}
      </div>

      <Dialog open={showEnableConfirm} onOpenChange={setShowEnableConfirm}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Enable all assets?</DialogTitle>
            <DialogDescription>
              This will enable {pendingEnable} inactive asset{pendingEnable !== 1 ? "s" : ""} in the current filter scope.
              More active assets increases API call volume, which may trigger rate limiting
              and slow down price updates for all assets.
            </DialogDescription>
          </DialogHeader>
          <DialogFooter>
            <button
              type="button"
              onClick={() => setShowEnableConfirm(false)}
              className="px-3 py-1.5 text-sm rounded-md border border-border text-secondary hover:text-primary cursor-pointer transition-colors"
            >
              Cancel
            </button>
            <button
              type="button"
              onClick={() => {
                setShowEnableConfirm(false);
                handleBatchToggle(true);
              }}
              className="px-3 py-1.5 text-sm rounded-md bg-primary text-primary-foreground hover:opacity-90 cursor-pointer transition-opacity"
            >
              Enable All
            </button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  );
}
