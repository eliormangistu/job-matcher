import { apiClient } from "./api-client";

import { BaseResponse } from "@/types/base";
import { UserData } from "@/types/user";

export function getCurrentUser(): Promise<BaseResponse<UserData>> {
  return apiClient<BaseResponse<UserData>>("/users/get_user");
}
