import { ENV } from "@/env";

export const config = {
  api: {
    baseUrl: ENV.apiUrl,
  },

  cv: {
    maxFileSize: 5 * 1024 * 1024,

    allowedFileTypes: ["application/pdf"],
    clientId: "",
  },
} as const;
