import { MAX_PASSWORD_LENGTH, MIN_PASSWORD_LENGTH } from "@/constants/password";
import { PasswordRequirements } from "@/types/password";

export function validatePassword(password: string): PasswordRequirements {
    return {
      minLength: password.length >= MIN_PASSWORD_LENGTH,
      maxLength: password.length <= MAX_PASSWORD_LENGTH,
      uppercase: /[A-Z]/.test(password),
      lowercase: /[a-z]/.test(password),
      number: /\d/.test(password),
      noSurroundingWhitespace: password === password.trim(),
    };
  }
  
  export function isPasswordValid(password: string): boolean {
    return Object.values(validatePassword(password)).every(Boolean);
  }