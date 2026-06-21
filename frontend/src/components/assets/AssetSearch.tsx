import { useState, useRef, useEffect } from "react";
import { X } from "lucide-react";
import { useAssetSearch, Asset } from "@/hooks/useAssets";
import { Command, CommandEmpty, CommandGroup, CommandInput, CommandItem, CommandList } from "@/components/ui/command";

interface AssetSearchProps {
  value: string;
  onChange: (symbol: string) => void;
  placeholder?: string;
}

export function AssetSearch({ value, onChange, placeholder = "Search asset..." }: AssetSearchProps) {
  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState("");
  const ref = useRef<HTMLDivElement>(null);

  const { data: searchData } = useAssetSearch(query) as { data: { items: Asset[] } | undefined };

  useEffect(() => {
    const handleClickOutside = (e: MouseEvent) => {
      if (ref.current && !ref.current.contains(e.target as Node)) {
        setOpen(false);
      }
    };
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Escape") {
      setOpen(false);
    }
  };

  const handleSelect = (symbol: string) => {
    onChange(symbol);
    setQuery("");
    setOpen(false);
  };

  const handleClear = () => {
    onChange("");
    setQuery("");
    setOpen(false);
  };

  if (value) {
    return (
      <div className="flex items-center gap-1.5 px-3 py-1.5 rounded-md bg-surface-3 border border-border text-sm">
        <span className="font-medium">{value}</span>
        <button
          type="button"
          onClick={handleClear}
          className="ml-1 rounded-sm opacity-60 hover:opacity-100 transition-opacity cursor-pointer"
        >
          <X className="h-3.5 w-3.5" />
        </button>
      </div>
    );
  }

  const results = searchData?.items || [];

  return (
    <div ref={ref} className="relative" onKeyDown={handleKeyDown}>
      <Command shouldFilter={false} className="border border-border rounded-md">
        <CommandInput
          placeholder={placeholder}
          value={query}
          onValueChange={(val) => {
            setQuery(val);
            if (val.length >= 2) setOpen(true);
            if (val.length < 2) setOpen(false);
          }}
          onFocus={() => {
            if (query.length >= 2) setOpen(true);
          }}
          className="bg-surface-3"
        />
        {open && (
          <div className="absolute top-full left-0 right-0 z-50 mt-1 rounded-md border border-border bg-popover shadow-lg">
            <CommandList>
              <CommandEmpty>No results found.</CommandEmpty>
              <CommandGroup>
                {results.map((asset: Asset) => (
                  <CommandItem
                    key={asset.symbol}
                    value={asset.symbol}
                    onSelect={() => handleSelect(asset.symbol)}
                    className="flex items-center justify-between cursor-pointer"
                  >
                    <div className="flex items-center gap-2 min-w-0">
                      <span className="font-medium text-sm">{asset.symbol}</span>
                      <span className="text-xs text-muted truncate max-w-[180px]">{asset.name}</span>
                    </div>
                    {asset.exchange && (
                      <span className="shrink-0 inline-flex items-center px-1 py-0.5 rounded text-[10px] font-medium bg-surface-3 text-secondary uppercase">
                        {asset.exchange}
                      </span>
                    )}
                  </CommandItem>
                ))}
              </CommandGroup>
            </CommandList>
          </div>
        )}
      </Command>
    </div>
  );
}
