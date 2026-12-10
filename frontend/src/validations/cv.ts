import { CONFIG } from "@/config/index";
import { ErrorMessage } from "@/constants/messages";

export function validateCV(file: File): void {
  if (!file) {
    throw new Error(ErrorMessage.CV_FILE_REQUIRED);
  }

  if (!CONFIG.cv.allowedFileTypes.includes(file.type as never)) {
    throw new Error(ErrorMessage.UNSUPPORTED_CV_FILE_TYPE);
  }

  if (file.size > CONFIG.cv.maxFileSize) {
    throw new Error(ErrorMessage.CV_FILE_TOO_LARGE);
  }
}
