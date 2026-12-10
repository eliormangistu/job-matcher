export const ErrorMessage = {
  REQUEST_FAILED: "Request failed",
  INVALID_OR_MISSING_RESET_LINK: "Invalid or missing reset link.",
  PASSWORDS_DO_NOT_MATCH: "Passwords do not match.",
  PASSWORD_RESET_REQUEST_FAILED: "Something went wrong. Please try again.",
  CV_FILE_REQUIRED: "CV file is required",
  UNSUPPORTED_CV_FILE_TYPE: "Unsupported CV file type",
  CV_FILE_TOO_LARGE: "CV file is too large",
  JOBS_LOAD_TITLE: "Could not load jobs",
  JOBS_LOAD_DESCRIPTION:
    "We couldn't load the jobs right now. Please try again later.",
} as const;

export const CommonMessage = {
  TRY_AGAIN: "Try again",
} as const;
