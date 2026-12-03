"use client";

import { GoogleLogin } from "@react-oauth/google";
import { googleLogin } from "@/api/auth";
import { useAuth } from "@/context/AuthContext";

interface GoogleLoginButtonProps {
  onLoginSuccess: () => void;
}

export default function GoogleLoginButton({
  onLoginSuccess,
}: GoogleLoginButtonProps) {
  const { refreshUser } = useAuth();

  return (
    <GoogleLogin
      onSuccess={async (credentialResponse) => {
        const credential = credentialResponse.credential;

        if (!credential) {
          console.error("Google token is missing");
          return;
        }

        try {
          await googleLogin(credential);

          await refreshUser();

          onLoginSuccess();
        } catch (error) {
          console.error("Google Login Failed:", error);
        }
      }}
      onError={() => {
        console.error("Google Login Failed");
      }}
    />
  );
}
