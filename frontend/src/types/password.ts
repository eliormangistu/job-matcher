export interface PasswordRequirements {
    minLength: boolean;
    maxLength: boolean;
    uppercase: boolean;
    lowercase: boolean;
    number: boolean;
    noSurroundingWhitespace: boolean;
  }

  export interface PasswordRequirementItem {
    key: keyof PasswordRequirements;
    label: string;
  }