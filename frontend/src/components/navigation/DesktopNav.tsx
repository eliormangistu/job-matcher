"use client";

import Image from "next/image";
import Link from "next/link";

import userIcon from "@/assets/images/red-yellow-flower.png";
import { routes } from "@/routes/routes";

import { DesktopNavProps } from "@/types/navbar";
import { Button } from "@/features/ui";

export default function DesktopNav({
  header,
  isUserMenuOpen,
  setIsUserMenuOpen,
  isAuthenticated,
  authLoading,
  user,
  onLogout,
  userMenuRef,
}: DesktopNavProps) {
  return (
    <nav className="main-nav desktop-nav" aria-label="Main navigation">
      <Link href={routes.home}>{header.home}</Link>

      <Link href={routes.jobs}>{header.jobs}</Link>

      <Link href={routes.cv}>{header.cvMatcher}</Link>

      <Link href={routes.analytics}>{header.analytics}</Link>

      <div className="user-menu" ref={userMenuRef}>
        <Button
          type="button"
          className="user-icon-button"
          onClick={() => setIsUserMenuOpen(!isUserMenuOpen)}
          aria-label="Open user menu"
          aria-expanded={isUserMenuOpen}
        >
          <Image src={userIcon} alt="User" width={24} height={24} />
        </Button>

        {isUserMenuOpen && (
          <div className="user-dropdown">
            {!authLoading && isAuthenticated ? (
              <>
                <div className="user-email">{user?.email}</div>

                <Link
                  href={routes.profile}
                  className="profile-link"
                  onClick={() => setIsUserMenuOpen(false)}
                >
                  Profile
                </Link>

                <Button
                  type="button"
                  className="logout-button"
                  onClick={onLogout}
                >
                  Logout
                </Button>
              </>
            ) : (
              <Link
                href={routes.login}
                className="user-login"
                onClick={() => setIsUserMenuOpen(false)}
              >
                Log in
              </Link>
            )}
          </div>
        )}
      </div>
    </nav>
  );
}
