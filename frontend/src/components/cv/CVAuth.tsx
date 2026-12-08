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
import { getCVMatches } from "@/api/cv";

export default function CVAuth() {
  const searchParams = useSearchParams();
  const isReplaceMode = searchParams.get("replace") === "1";

  const { isAuthenticated, loading: authLoading } = useAuth();
  const [result, setResult] = useState<CVUploadData | null>(null);
  const [isUploading, setIsUploading] = useState(false);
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

    getCVMatches()
      .then((response) => {
        if (response.data.length === 0) {
          return;
        }

        setResult({
          filename: "",
          profile: {
            summary: null,
            skills: [],
            roles: [],
            years_of_experience: null,
            education: [],
            languages: [],
            industries: [],
          },
          matches: response.data,
        });
      })
      .catch(() => {
        setResult(null);
      });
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

    const showUpload = (isReplaceMode && !replaceCompleted) || !result;

    if (showUpload) {
      return (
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
    }

    return <CVMatcher matches={result.matches} />;
  }

  return (
    <main className="cv-auth" aria-labelledby="cv-auth-title">
      <div className="cv-auth-card">
        <h1 id="cv-auth-title">{cvContent.title}</h1>

        <p className="cv-auth-subtitle">{cvContent.subtitle}</p>

        <div className="cv-auth-login" aria-label="Google authentication">
          <GoogleLoginButton onLoginSuccess={() => window.location.reload()} />
        </div>
      </div>
    </main>
  );
}
