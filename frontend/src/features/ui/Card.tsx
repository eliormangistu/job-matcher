import type { ComponentPropsWithRef, ElementType } from "react";

type CardProps<T extends ElementType = "div"> = {
  as?: T;
  className?: string;
  variant?: "retro";
} & Omit<ComponentPropsWithRef<T>, "as" | "className" | "variant">;

export default function Card<T extends ElementType = "div">({
  as,
  className = "",
  variant,
  ...props
}: CardProps<T>) {
  const Element = as ?? "div";
  const variantClass = variant ? `ui-card--${variant}` : "";

  return (
    <Element
      className={`ui-card ${variantClass} ${className}`.trim()}
      {...props}
    />
  );
}
