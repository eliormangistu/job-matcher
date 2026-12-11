import { ENV } from "../env/";

export const config = {
  api: {
    baseUrl: ENV.apiUrl,
  },

  cv: {
    maxFileSize: 5 * 1024 * 1024,

    allowedFileTypes: ["application/pdf"],

    clientId:
      "911208918740-spdmveeikpdcurrab50ajtv7g1u4mhti.apps.googleusercontent.com",
  },
} as const;
