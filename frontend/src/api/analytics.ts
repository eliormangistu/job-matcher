import { apiClient } from "./api-client";

import { BaseResponse } from "@/types/base";
import { MarketInsightsData } from "@/types/analytics";

interface FetchMarketInsightsParams {
  field?: string | null;
  remoteOnly?: boolean;
  userId?: number | null;
}

export function getMarketInsights({
  field,
  remoteOnly = false,
  userId,
}: FetchMarketInsightsParams = {}): Promise<BaseResponse<MarketInsightsData>> {
  const params = new URLSearchParams();

  if (field && field !== "All") {
    params.set("field", field);
  }

  if (remoteOnly) {
    params.set("remote_only", "true");
  }

  if (userId !== null && userId !== undefined) {
    params.set("user_id", String(userId));
  }

  const queryString = params.toString();
  const endpoint = queryString
    ? `/analytics/market_insights?${queryString}`
    : "/analytics/market_insights";

  return apiClient<BaseResponse<MarketInsightsData>>(endpoint);
}
