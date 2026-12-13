"use client";

import { FormEvent, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import Link from "next/link";

import { resetPassword } from "@/api/auth";
import { routes } from "@/routes/routes";
import { ErrorMessage } from "@/constants/messages";
import { ApiError } from "@/lib/api-error";
import { isPasswordValid } from "@/validations/password";

import PasswordRequirements from "@/components/auth/PasswordRequirements";

import { useContent } from "@/hooks/content";

import "@/styles/pages/_register.scss";

export default function ResetPassword() {
  const router = useRouter();
  const searchParams = useSearchParams();

  const token = searchParams.get("token");

  const { content, loading: contentLoading } = useContent();

  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState(false);
  const [successMessage, setSuccessMessage] = useState("");

  if (contentLoading || !content) {
    return null;
  }

  const passwordValid = isPasswordValid(password);
  const passwordsMatch =
    password.length > 0 && password === confirmPassword;

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");

    if (!token) {
      setError(ErrorMessage.INVALID_OR_MISSING_RESET_LINK);
      return;
    }

    if (!passwordValid || !passwordsMatch) {
      return;
    }

    setLoading(true);

    try {
      const response = await resetPassword(token, password);

      setSuccessMessage(response.message);
      setSuccess(true);
    } catch (error) {
      console.error("Password reset failed:", error);

      setError(
        error instanceof ApiError
          ? error.message
          : ErrorMessage.PASSWORD_RESET_REQUEST_FAILED,
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="register-page">
      <section className="register-card">
        <h1>Reset Password</h1>

        {success ? (
          <>
            <p className="reset-message">{successMessage}</p>

            <button
              type="button"
              className="register-button"
              onClick={() => router.push(routes.login)}
            >
              Back to login
            </button>
          </>
        ) : (
          <>
            <p className="reset-message">
              Enter your new password below.
            </p>

            <form onSubmit={handleSubmit} className="register-form">
              <label htmlFor="password">New password</label>

              <input
                id="password"
                type="password"
                value={password}
                onChange={(event) => {
                  setPassword(event.target.value);
                  setError("");
                }}
                required
                maxLength={128}
                autoComplete="new-password"
              />

              <PasswordRequirements password={password} />

              <label htmlFor="confirmPassword">
                Confirm new password
              </label>

              <input
                id="confirmPassword"
                type="password"
                value={confirmPassword}
                onChange={(event) => {
                  setConfirmPassword(event.target.value);
                  setError("");
                }}
                required
                maxLength={128}
                autoComplete="new-password"
              />

              {confirmPassword.length > 0 && (
                <p
                  className={
                    passwordsMatch ? "password-match" : "password-error"
                  }
                >
                  {passwordsMatch
                    ? "Passwords match"
                    : "Passwords do not match"}
                </p>
              )}

              {error && <p className="register-error">{error}</p>}

              <button
                type="submit"
                className="register-button"
                disabled={
                  loading ||
                  !token ||
                  !passwordValid ||
                  !passwordsMatch
                }
              >
                {loading ? "Updating..." : "Update password"}
              </button>
            </form>

            <Link
              href={routes.forgotPassword}
              className="login-link"
            >
              Request a new reset link
            </Link>
          </>
        )}
      </section>
    </main>
  );
}