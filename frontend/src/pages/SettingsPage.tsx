import { useState, useEffect, useCallback } from "react";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogDescription,
  DialogFooter,
} from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Input } from "@/components/ui/input";
import {
  api,
  getLlmSettings,
  setLlmSettings,
  getApiUsage,
  type LlmSettings,
  type ApiUsageResponse,
  type ProviderUsage,
} from "@/lib/api";
import { useQueryClient } from "@tanstack/react-query";
import { ErrorBanner } from "@/components/shared/ErrorBanner";
import { AssetManagement } from "@/components/settings/AssetManagement";

const PROVIDER_LABELS: Record<string, string> = {
  opencode_zen: "OpenCode Zen",
  nvidia: "NVIDIA NIM",
  deepseek: "DeepSeek",
  anthropic: "Anthropic",
};

const USAGE_PROVIDER_LABELS: Record<string, string> = {
  yfinance: "Yahoo Finance",
  alphavantage: "Alpha Vantage",
  finnhub: "Finnhub",
  coingecko: "CoinGecko",
  binance: "Binance",
  newsapi: "NewsAPI",
  finnhub_news: "Finnhub News",
  yahoo_rss: "Yahoo RSS",
  reddit: "Reddit",
  twitter: "Twitter/X",
  sec_edgar: "SEC EDGAR",
  frankfurter: "Frankfurter FX",
  opencode_zen: "OpenCode Zen",
  nvidia: "NVIDIA NIM",
  deepseek: "DeepSeek",
  anthropic: "Anthropic",
};

function statusColor(s: ProviderUsage): string {
  if (s.rate_limited > 0) return "text-amber-500";
  if (s.failure > 0 && s.failure > s.success) return "text-destructive";
  if (s.total === 0) return "text-secondary";
  return "text-positive";
}

function dailyBar(s: ProviderUsage): React.ReactNode {
  if (s.daily_limit == null || s.daily_remaining == null) return null;
  const used = s.daily_limit - s.daily_remaining;
  const pct = Math.min(100, (used / s.daily_limit) * 100);
  const barColor =
    pct > 90 ? "bg-destructive" : pct > 70 ? "bg-amber-500" : "bg-positive";
  return (
    <div className="mt-2">
      <div className="flex justify-between text-xs text-secondary mb-1">
        <span>{used} / {s.daily_limit}</span>
        <span>{s.daily_remaining} left</span>
      </div>
      <div className="h-1.5 bg-surface-2 rounded-full overflow-hidden">
        <div
          className={`h-full rounded-full transition-all ${barColor}`}
          style={{ width: `${pct}%` }}
        />
      </div>
    </div>
  );
}

function ProviderCard({ name, stats }: { name: string; stats: ProviderUsage }) {
  const label = USAGE_PROVIDER_LABELS[name] || name;
  return (
    <div className="border border-border rounded-md p-3 space-y-1.5">
      <div className="flex items-center justify-between">
        <span className="text-sm font-medium text-primary truncate">{label}</span>
        <span className={`text-xs font-semibold ${statusColor(stats)}`}>
          {stats.total === 0
            ? "Idle"
            : stats.rate_limited > 0
            ? "Rate Limited"
            : stats.failure > stats.success
            ? "Errors"
            : "OK"}
        </span>
      </div>
      <div className="grid grid-cols-3 gap-1 text-xs text-secondary">
        <div>
          <span className="text-primary">{stats.total}</span> total
        </div>
        <div>
          <span className="text-positive">{stats.success}</span> ok
        </div>
        <div>
          <span className={stats.rate_limited > 0 ? "text-amber-500" : stats.failure > 0 ? "text-destructive" : ""}>
            {stats.rate_limited || stats.failure || 0}
          </span>{" "}
          fail
        </div>
      </div>
      {stats.last_request_ago_secs != null && (
        <div className="text-xs text-secondary">
          Last: {stats.last_request_ago_secs < 60
            ? `${Math.round(stats.last_request_ago_secs)}s ago`
            : stats.last_request_ago_secs < 3600
            ? `${Math.round(stats.last_request_ago_secs / 60)}m ago`
            : `${Math.round(stats.last_request_ago_secs / 3600)}h ago`}
        </div>
      )}
      {stats.last_error && (
        <div className="text-xs text-destructive truncate" title={stats.last_error}>
          {stats.last_error}
        </div>
      )}
      {dailyBar(stats)}
    </div>
  );
}

export default function SettingsPage() {
  const [showReset, setShowReset] = useState(false);
  const [isResetting, setIsResetting] = useState(false);
  const [resetError, setResetError] = useState<string | null>(null);
  const [resetDone, setResetDone] = useState(false);
  const queryClient = useQueryClient();

  const [llmSettings, setLlmSettingsState] = useState<LlmSettings | null>(null);
  const [llmLoading, setLlmLoading] = useState(true);
  const [selectedProvider, setSelectedProvider] = useState("");
  const [selectedModel, setSelectedModel] = useState("");
  const [saving, setSaving] = useState(false);
  const [llmSaved, setLlmSaved] = useState(false);
  const [llmError, setLlmError] = useState<string | null>(null);

  const [usage, setUsage] = useState<ApiUsageResponse | null>(null);
  const [usageLoading, setUsageLoading] = useState(true);
  const [usageError, setUsageError] = useState<string | null>(null);

  const refreshUsage = useCallback(() => {
    setUsageLoading(true);
    setUsageError(null);
    getApiUsage()
      .then((data) => setUsage(data))
      .catch(() => setUsageError("Failed to load API usage"))
      .finally(() => setUsageLoading(false));
  }, []);

  useEffect(() => {
    refreshUsage();
  }, [refreshUsage]);

  useEffect(() => {
    getLlmSettings()
      .then((data) => {
        setLlmSettingsState(data);
        setSelectedProvider(data.current.provider);
        setSelectedModel(data.current.model);
      })
      .catch(() => setLlmError("Failed to load LLM settings"))
      .finally(() => setLlmLoading(false));
  }, []);

  const handleProviderChange = (provider: string) => {
    setSelectedProvider(provider);
    if (llmSettings?.available[provider]) {
      setSelectedModel(llmSettings.available[provider].primary_model);
    }
    setLlmSaved(false);
  };

  const handleSaveLlm = async () => {
    setSaving(true);
    setLlmError(null);
    try {
      const data = await setLlmSettings(selectedProvider, selectedModel);
      setLlmSettingsState(data);
      setLlmSaved(true);
    } catch (err) {
      setLlmError((err as Error)?.message || "Failed to save");
    } finally {
      setSaving(false);
    }
  };

  const handleReset = async () => {
    setIsResetting(true);
    setResetError(null);
    try {
      await api.post("/api/v1/portfolio/reset", { confirm: true });
      setResetDone(true);
      setShowReset(false);
      queryClient.invalidateQueries({ queryKey: ["portfolio"] });
      queryClient.invalidateQueries({ queryKey: ["positions"] });
      queryClient.invalidateQueries({ queryKey: ["orders"] });
    } catch (err) {
      setResetError((err as Error)?.message || "Reset failed");
    } finally {
      setIsResetting(false);
    }
  };

  return (
    <div className="space-y-6">
      <h1 className="text-xl font-semibold">Settings</h1>

      <div className="bg-surface-1 border border-border rounded-lg p-6 space-y-4">
        <div>
          <h2 className="text-base font-semibold mb-1">AI Model</h2>
          <p className="text-sm text-secondary">
            Choose the LLM provider and model used for AI trade recommendations.
          </p>
        </div>

        {llmError && (
          <ErrorBanner message={llmError} onDismiss={() => setLlmError(null)} />
        )}

        {llmLoading ? (
          <p className="text-sm text-secondary">Loading...</p>
        ) : llmSettings ? (
          <div className="space-y-3">
            <div className="flex flex-col gap-1.5">
              <label className="text-sm font-medium text-secondary">Provider</label>
              <Select value={selectedProvider} onValueChange={handleProviderChange}>
                <SelectTrigger className="w-full max-w-xs cursor-pointer">
                  <SelectValue placeholder="Select provider" />
                </SelectTrigger>
                <SelectContent>
                  {Object.keys(llmSettings.available).map((p) => (
                    <SelectItem key={p} value={p} className="cursor-pointer">
                      {PROVIDER_LABELS[p] || p}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            <div className="flex flex-col gap-1.5">
              <label className="text-sm font-medium text-secondary">Model</label>
              <Input
                value={selectedModel}
                onChange={(e) => {
                  setSelectedModel(e.target.value);
                  setLlmSaved(false);
                }}
                className="max-w-xs"
                placeholder="e.g. deepseek-v4-flash-free"
              />
            </div>

            <div className="flex items-center gap-3">
              <Button
                onClick={handleSaveLlm}
                disabled={saving || !selectedProvider}
                className="cursor-pointer"
              >
                {saving ? "Saving..." : "Save"}
              </Button>
              {llmSaved && (
                <span className="text-sm text-positive">Saved</span>
              )}
            </div>
          </div>
        ) : null}
      </div>

      <div className="bg-surface-1 border border-border rounded-lg p-6 space-y-4">
        <div>
          <h2 className="text-base font-semibold mb-1">Portfolio</h2>
          <p className="text-sm text-secondary">
            Reset your portfolio to start fresh. This will liquidate all positions and reset cash to 100,000 INR.
          </p>
        </div>

        {resetError && (
          <ErrorBanner message={resetError} onDismiss={() => setResetError(null)} />
        )}

        {resetDone ? (
          <div className="text-sm text-positive">
            Portfolio has been reset. Your cash balance is now 100,000 INR.
          </div>
        ) : (
          <Button
            variant="destructive"
            onClick={() => setShowReset(true)}
            className="bg-destructive text-destructive-foreground hover:bg-[#B91C1C] cursor-pointer"
          >
            Reset Portfolio
          </Button>
        )}
      </div>

      <div className="bg-surface-1 border border-border rounded-lg p-6 space-y-4">
        <div>
          <h2 className="text-base font-semibold mb-1">Asset Management</h2>
          <p className="text-sm text-secondary">
            Enable or disable tracked assets. Only active assets receive price updates.
          </p>
        </div>
        <AssetManagement />
      </div>

      <div className="bg-surface-1 border border-border rounded-lg p-6 space-y-4">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-base font-semibold mb-1">API Usage</h2>
            <p className="text-sm text-secondary">
              External API request counts since server start. Resets on restart.
            </p>
          </div>
          <Button
            variant="outline"
            size="sm"
            onClick={refreshUsage}
            disabled={usageLoading}
            className="cursor-pointer text-sm"
          >
            {usageLoading ? "..." : "Refresh"}
          </Button>
        </div>

        {usageError && (
          <ErrorBanner message={usageError} onDismiss={() => setUsageError(null)} />
        )}

        {usageLoading && !usage ? (
          <p className="text-sm text-secondary">Loading...</p>
        ) : usage ? (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-3">
            {Object.entries(usage.providers)
              .sort(([, a], [, b]) => b.total - a.total)
              .map(([name, s]) => (
                <ProviderCard key={name} name={name} stats={s} />
              ))}
          </div>
        ) : null}
      </div>

      <Dialog open={showReset} onOpenChange={(o) => !o && setShowReset(false)}>
        <DialogContent className="bg-surface-1 border border-border text-primary">
          <DialogHeader>
            <DialogTitle className="text-base font-semibold">Reset Portfolio</DialogTitle>
            <DialogDescription className="text-sm text-secondary mt-2">
              This will liquidate all positions, clear trade history, and reset cash to 100,000 INR. This action cannot be undone.
            </DialogDescription>
          </DialogHeader>
          <DialogFooter className="flex gap-2 mt-4">
            <Button
              variant="outline"
              onClick={() => setShowReset(false)}
              className="border-border text-secondary hover:text-primary"
            >
              Keep Portfolio
            </Button>
            <Button
              variant="destructive"
              onClick={handleReset}
              disabled={isResetting}
              className="bg-destructive text-destructive-foreground hover:bg-[#B91C1C]"
            >
              {isResetting ? "Resetting..." : "Reset Portfolio"}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  );
}
