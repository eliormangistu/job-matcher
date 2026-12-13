import type { ComponentPropsWithoutRef } from "react";

type InputProps = ComponentPropsWithoutRef<"input"> & {
  variant?: "profile";
};

export default function Input({
  className = "",
  variant,
  ...props
}: InputProps) {
  const variantClass = variant ? `ui-input--${variant}` : "";

  return (
    <input
      className={`ui-input ${variantClass} ${className}`.trim()}
      {...props}
    />
  );
}
