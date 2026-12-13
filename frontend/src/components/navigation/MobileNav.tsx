"use client";

import Link from "next/link";

import { routes } from "@/routes/routes";

import { MobileNavProps } from "@/types/navbar";
import { Button } from "@/features/ui";

export default function MobileNav({
  header,
  isOpen,
  setIsOpen,
  isAuthenticated,
  authLoading,
  onLogout,
  menuRef,
}: MobileNavProps) {
  return (
    <>
      <div ref={menuRef}>
        <Button
          type="button"
          className="mobile-menu-button"
          onClick={() => setIsOpen(!isOpen)}
          aria-label={isOpen ? "Close navigation menu" : "Open navigation menu"}
          aria-expanded={isOpen}
        >
          ☰
        </Button>

        {isOpen && (
          <nav className="mobile-nav" aria-label="Mobile navigation">
            <Link
              href={routes.home}
              className="mobile-nav-button"
              onClick={() => setIsOpen(false)}
            >
              {header.home}
            </Link>

            <Link
              href={routes.jobs}
              className="mobile-nav-button"
              onClick={() => setIsOpen(false)}
            >
              {header.jobs}
            </Link>

            <Link
              href={routes.cv}
              className="mobile-nav-button"
              onClick={() => setIsOpen(false)}
            >
              {header.cvMatcher}
            </Link>

            <Link
              href={routes.analytics}
              className="mobile-nav-button"
              onClick={() => setIsOpen(false)}
            >
              {header.analytics}
            </Link>

            {!authLoading && isAuthenticated ? (
              <>
                <Link
                  href={routes.profile}
                  className="mobile-nav-link"
                  onClick={() => setIsOpen(false)}
                >
                  Profile
                </Link>

                <Button
                  type="button"
                  className="mobile-nav-link"
                  onClick={onLogout}
                >
                  Logout
                </Button>
              </>
            ) : (
              <Link
                href={routes.login}
                className="mobile-nav-link"
                onClick={() => setIsOpen(false)}
              >
                Log in
              </Link>
            )}
          </nav>
        )}
      </div>
    </>
  );
}
