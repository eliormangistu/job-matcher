import type { ComponentPropsWithRef } from "react";

type ButtonProps = ComponentPropsWithRef<"button"> & {
  variant?: "primary";
};

export default function Button({
  className = "",
  variant,
  ...props
}: ButtonProps) {
  const variantClass = variant ? `ui-button--${variant}` : "";

  return (
    <button
      className={`ui-button ${variantClass} ${className}`.trim()}
      {...props}
    />
  );
}
