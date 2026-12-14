"use client";

import Image from "next/image";

import { useContent } from "@/hooks/content";

import "@/styles/layout/_footer.scss";

export default function Footer() {
  const { content, loading } = useContent();

  if (loading || !content) {
    return null;
  }

  const footer = content.footer;

  return (
    <footer className="site-footer">
      <p>
        {footer.copyright}

      </p>
    </footer>
  );
}
