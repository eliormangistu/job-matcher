import { ApiError } from "@/lib/api-error";
import { BaseResponse } from "@/types/base";
import { ErrorMessage } from "@/constants/messages";

export function requestInterceptor(
  endpoint: string,
  options: RequestInit = {},
): RequestInit {
  const headers = new Headers(options.headers);
  const method = (options.method ?? "GET").toUpperCase();

  const csrfToken = document.cookie
    .split("; ")
    .find((cookie) => cookie.startsWith("csrf_token="))
    ?.split("=")[1];

  if (["POST", "PUT", "PATCH", "DELETE"].includes(method)) {
    if (csrfToken) {
      headers.set("X-CSRF-Token", decodeURIComponent(csrfToken));
    }
  }

  return {
    ...options,
    credentials: "include",
    headers,
  };
}

export async function responseInterceptor(
  response: Response,
): Promise<Response> {
  let errorMessage: string = ErrorMessage.REQUEST_FAILED;
  let errorResponse:
    | Partial<Pick<BaseResponse<unknown>, "success" | "status_code" | "message">>
    | undefined;

  try {
    const body: unknown = await response.clone().json();
    if (typeof body === "object" && body !== null) {
      errorResponse = body;
    }
  } catch {
    if (response.ok) {
      return response;
    }
  }

  if (response.ok && errorResponse?.success !== false) {
    return response;
  }

  if (errorResponse?.message) {
    errorMessage = errorResponse.message;
  }

  throw new ApiError(
    errorResponse?.status_code ?? response.status,
    errorMessage,
  );
}
