"use client";

import { useEffect, useState } from "react";
import { useSearchParams } from "next/navigation";

import CVMatcher from "@/components/cv/CVMatcher";
import "@/styles/components/cv/_cv-auth.scss";

import { CVUploadData } from "@/types/cv";
import CVUpload from "@/components/cv/CVUpload";
import Loader from "@/components/ui/Loader";
import { useContent } from "@/hooks/content";
import GoogleLoginButton from "@/components/auth/GoogleLoginButton";
import { useAuth } from "@/context/AuthContext";
import { getCV, getCVMatches } from "@/api/cv";
import { Card } from "@/features/ui";

export default function CVAuth() {
  const searchParams = useSearchParams();
  const isReplaceMode = searchParams.get("replace") === "1";

  const { isAuthenticated, loading: authLoading } = useAuth();
  const [result, setResult] = useState<CVUploadData | null>(null);
  const [isUploading, setIsUploading] = useState(false);
  const [hasLoadedSavedData, setHasLoadedSavedData] = useState(false);
  const [replaceCompletion, setReplaceCompletion] = useState<{
    mode: boolean;
    completed: boolean;
  }>({
    mode: isReplaceMode,
    completed: false,
  });

  const replaceCompleted =
    replaceCompletion.mode === isReplaceMode && replaceCompletion.completed;
  const { content, loading } = useContent();

  useEffect(() => {
    if (!isAuthenticated) {
      return;
    }

    // במצב החלפת קורות חיים שעדיין לא הושלמה — לא טוענים את ההתאמות הישנות
    if (isReplaceMode && !replaceCompleted) {
      return;
    }

    let active = true;

    Promise.all([getCV(), getCVMatches()])
      .then(([cvResponse, matchesResponse]) => {
        if (!active) {
          return;
        }

        const cv = cvResponse.data;
        if (!cv) {
          setResult(null);
          return;
        }

        setResult({
          filename: cv.filename,
          profile: {
            summary: cv.summary,
            skills: cv.skills,
            roles: cv.job_titles,
            years_of_experience: cv.years_of_experience,
            education: cv.education,
            languages: cv.languages,
            industries: cv.industries,
          },
          matches: matchesResponse.data,
        });
      })
      .catch((error: unknown) => {
        console.error("Failed to load saved CV:", error);
        if (active) {
          setResult(null);
        }
      })
      .finally(() => {
        if (active) {
          setHasLoadedSavedData(true);
        }
      });

    return () => {
      active = false;
    };
  }, [isAuthenticated, isReplaceMode, replaceCompleted]);

  if (loading || !content) {
    return <Loader text={content?.loaderpage.loadingText} />;
  }

  const cvContent = content.cvpage;

  if (authLoading) {
    return <Loader text={content.loaderpage.loadingText} />;
  }

  if (isAuthenticated) {
    if (isUploading) {
      return <Loader text={content.loaderpage.loadingText} />;
    }

    const uploadView = (
      <CVUpload
        mode={isReplaceMode ? "update" : "upload"}
        onUploadStart={() => setIsUploading(true)}
        onUploadError={() => setIsUploading(false)}
        onUploadComplete={(data) => {
          setResult(data);
          setReplaceCompletion({
            mode: isReplaceMode,
            completed: true,
          });
          setIsUploading(false);
        }}
      />
    );

    if (isReplaceMode && !replaceCompleted) {
      return uploadView;
    }

    if (!hasLoadedSavedData) {
      return <Loader text={content.loaderpage.loadingText} />;
    }

    if (!result) {
      return uploadView;
    }

    return (
      <>
        <CVMatcher matches={result.matches} />
        {/* {(result.profile.summary || result.profile.skills.length > 0) && (
            <section className="cv-profile" aria-labelledby="cv-profile-title">
              <h2 id="cv-profile-title">CV profile</h2>
              {result.profile.summary && (
                <div>
                  <h3>Summary</h3>
                  <p>{result.profile.summary}</p>
                </div>
              )}
              {result.profile.skills.length > 0 && (
                <div>
                  <h3>Skills</h3>
                  <p>{result.profile.skills.join(" · ")}</p>
                </div>
              )}
            </section>
          )} */}
      </>
    );
  }

  return (
    <main className="cv-auth" aria-labelledby="cv-auth-title">
      <Card className="cv-auth-card">
        <h1 id="cv-auth-title">{cvContent.title}</h1>

        <p className="cv-auth-subtitle">{cvContent.subtitle}</p>

        <div className="cv-auth-login" aria-label="Google authentication">
          <GoogleLoginButton onLoginSuccess={() => window.location.reload()} />
        </div>
      </Card>
    </main>
  );
}
