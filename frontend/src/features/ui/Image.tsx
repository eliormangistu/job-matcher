import NextImage, { type ImageProps as NextImageProps } from "next/image";

type ImageProps = Omit<
  NextImageProps,
  "fill" | "height" | "unoptimized" | "width"
> & {
  height: number;
  width: number;
};

export default function Image({ src, ...props }: ImageProps) {
  const isDirectSource =
    typeof src === "string" &&
    (src.startsWith("//") || !src.startsWith("/"));

  return <NextImage {...props} src={src} unoptimized={isDirectSource} />;
}
