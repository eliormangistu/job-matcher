"use client";

import { useEffect, useState } from "react";
import Link from "next/link";

import CVMatcher from "@/components/cv/CVMatcher";
import ProfileDetails from "@/components/profile/ProfileDetails";
import { useAuth } from "@/context/AuthContext";
import { useContent } from "@/hooks/content";

import { routes } from "@/routes/routes";
import { MatchResult } from "@/types/match";
import { CVResponse } from "@/types/cv";

import { deleteAccount } from "@/api/auth";
import { getCV, getCVMatches } from "@/api/cv";
import { Button, Card, Image, Modal } from "@/features/ui";

import "@/styles/features/profile/_profile.scss";

export default function Profile() {
  const { user, logout } = useAuth();
  const { content, loading: contentLoading } = useContent();

  const [cv, setCV] = useState<CVResponse | null>(null);
  const [matches, setMatches] = useState<MatchResult[]>([]);
  const [loading, setLoading] = useState(true);
  const [isDeleteModalOpen, setIsDeleteModalOpen] = useState(false);
  const [isProfileDetailsOpen, setIsProfileDetailsOpen] = useState(false);

  useEffect(() => {
    async function loadProfile() {
      try {
        const [cvResponse, matchesResponse] = await Promise.all([
          getCV(),
          getCVMatches(),
        ]);

        setCV(cvResponse.data);
        setMatches(matchesResponse.data);
      } finally {
        setLoading(false);
      }
    }

    loadProfile();
  }, []);

  async function handleDeleteAccount() {
    await deleteAccount();
    await logout();
    window.location.href = routes.login;
  }

  if (loading || contentLoading || !content) {
    return null;
  }

  const profile = content.profilepage;

  return (
    <main className="profile-page">
      <Card as="section" className="profile-header" variant="retro">
        <div>
          <p className="profile-eyebrow">{profile.profileEyebrow}</p>

          <h1>
            {profile.welcomeText}
            {user?.name ? `, ${user.name}` : ""}
          </h1>

          <p className="profile-subtitle">{profile.subtitle}</p>
        </div>
      </Card>

      <section className="profile-info">
        <Card as="article" className="profile-card">
          <p className="profile-eyebrow">{profile.accountEyebrow}</p>

          <h2>{profile.yourDetailsTitle}</h2>

          <div className="profile-account-avatar">
            {user?.avatar_url ? (
              <Image
                src={user.avatar_url}
                alt="Profile picture"
                width={88}
                height={88}
                className="ui-image--avatar"
              />
            ) : (
              <span>{user?.name?.charAt(0).toUpperCase() || "?"}</span>
            )}
          </div>

          <div className="profile-details">
            <div>
              <span>{profile.nameLabel}</span>
              <strong>{user?.name || "—"}</strong>
            </div>

            <div>
              <span>{profile.emailLabel}</span>
              <strong>{user?.email || "—"}</strong>
            </div>
          </div>

          <Button
            type="button"
            className="profile-cv-button"
            onClick={() => setIsProfileDetailsOpen(true)}
          >
            Edit Profile
          </Button>
        </Card>

        <Card as="article" className="profile-card">
          <p className="profile-eyebrow">{profile.cvEyebrow}</p>

          <h2>{profile.cvTitle}</h2>

          {cv && (cv.summary || cv.skills.length > 0) ? (
            <section className="profile-cv" aria-label="CV summary and skills">
              {cv.summary && (
                <div>
                  <h3>Summary</h3>
                  <p>{cv.summary}</p>
                </div>
              )}
              {cv.skills.length > 0 && (
                <div>
                  <h3>Skills</h3>
                  <p>{cv.skills.join(" · ")}</p>
                </div>
              )}
            </section>
          ) : null}

          <p className="profile-card-text">
            {cv ? cv.filename : profile.noCVText}
          </p>

          <Link
            href={cv ? `${routes.cv}?replace=1` : routes.cv}
            className="profile-cv-button"
          >
            {cv ? profile.updateCVButton : profile.uploadCVButton}
          </Link>
        </Card>
      </section>

      <section className="profile-matches">
        <div className="profile-section-header">
          <div>
            <p className="profile-eyebrow">{profile.resultsEyebrow}</p>

            <h2>{profile.matchedJobsTitle}</h2>
          </div>

          <span className="profile-match-count">
            {matches.length} {profile.matchesLabel}
          </span>
        </div>

        {matches.length > 0 ? (
          <CVMatcher matches={matches} />
        ) : (
          <Card className="profile-empty">
            <h3>{profile.noMatchesTitle}</h3>

            <p>{profile.noMatchesText}</p>

            <Link href={routes.cv} className="profile-cv-button">
              {profile.uploadCVButton}
            </Link>
          </Card>
        )}
      </section>

      <section className="profile-danger-zone">
        <div>
          <p className="profile-eyebrow">{profile.dangerZoneEyebrow}</p>

          <h2>{profile.deleteAccountTitle}</h2>

          <p>{profile.deleteAccountMessage}</p>
        </div>

        <Button
          type="button"
          className="profile-delete-button"
          onClick={() => setIsDeleteModalOpen(true)}
        >
          {profile.deleteAccountButton}
        </Button>
      </section>

      <Modal
        isOpen={isDeleteModalOpen}
        title={profile.deleteModalTitle}
        message={profile.deleteModalMessage}
        confirmLabel={profile.deleteModalConfirm}
        cancelLabel={profile.deleteModalCancel}
        onCancel={() => setIsDeleteModalOpen(false)}
        onConfirm={handleDeleteAccount}
      />
      <ProfileDetails
        isOpen={isProfileDetailsOpen}
        onClose={() => setIsProfileDetailsOpen(false)}
      />
    </main>
  );
}
