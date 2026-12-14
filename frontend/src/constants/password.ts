import type { PasswordRequirementItem } from "@/types/password";

export const MIN_PASSWORD_LENGTH = 12;
export const MAX_PASSWORD_LENGTH = 128;

export const PASSWORD_REQUIREMENTS: PasswordRequirementItem[] = [
  { key: "minLength", label: "At least 12 characters" },
  { key: "maxLength", label: "No more than 128 characters" },
  { key: "uppercase", label: "One uppercase letter (A-Z)" },
  { key: "lowercase", label: "One lowercase letter (a-z)" },
  { key: "number", label: "One number (0-9)" },
  {
    key: "noSurroundingWhitespace",
    label: "No leading or trailing whitespace",
  },
];