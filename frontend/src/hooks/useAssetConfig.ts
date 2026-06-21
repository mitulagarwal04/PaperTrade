import { useQuery, useQueryClient } from "@tanstack/react-query";
import {
  getAssetConfig,
  type AssetConfigItem,
  type AssetConfigList,
} from "@/lib/api";

export type { AssetConfigItem, AssetConfigList };

export function useAssetConfig(params: {
  exchange?: string;
  asset_type?: string;
  is_active?: boolean;
  search?: string;
  skip?: number;
  limit?: number;
}) {
  return useQuery({
    queryKey: ["asset-config", params],
    queryFn: () => getAssetConfig(params),
    staleTime: 10_000,
  });
}

export function useAssetConfigMutations() {
  const queryClient = useQueryClient();

  const invalidate = () => {
    queryClient.invalidateQueries({ queryKey: ["asset-config"] });
    queryClient.invalidateQueries({ queryKey: ["assets"] });
  };

  return { invalidate };
}
