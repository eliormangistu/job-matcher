import { apiClient } from "./api-client";

import { BaseResponse } from "@/types/base";
import { MarketInsightsData } from "@/types/insight";

interface FetchMarketInsightsParams {
  field?: string | null;
  remoteOnly?: boolean;
}

export function getMarketInsights({
  field,
  remoteOnly = false,
}: FetchMarketInsightsParams = {}): Promise<BaseResponse<MarketInsightsData>> {
  const params = new URLSearchParams();

  if (field && field !== "All") {
    params.set("field", field);
  }

  if (remoteOnly) {
    params.set("remote_only", "true");
  }

  const queryString = params.toString();
  const endpoint = queryString
    ? `/insights/market_insights?${queryString}`
    : "/insights/market_insights";

  return apiClient<BaseResponse<MarketInsightsData>>(endpoint);
}
