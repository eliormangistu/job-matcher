import { apiClient } from "./api-client";

import { BaseResponse } from "@/types/base";
import { UserData } from "@/types/user";

export function getCurrentUser(): Promise<BaseResponse<UserData>> {
  return apiClient<BaseResponse<UserData>>("/users/get_user");
}

export function updateUserProfile(
  formData: FormData,
): Promise<BaseResponse<UserData>> {
  return apiClient<BaseResponse<UserData>>("/users/update_user_profile", {
    method: "PATCH",
    body: formData,
  });
}

export function deleteUserAvatar(): Promise<BaseResponse<unknown>> {
  return apiClient<BaseResponse<unknown>>("/users/delete_user_avatar", {
    method: "DELETE",
  });
}
