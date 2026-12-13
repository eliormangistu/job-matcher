"use client";

import { FormEvent, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import Link from "next/link";

import { resetPassword } from "@/api/auth";
import { routes } from "@/routes/routes";
import { ErrorMessage } from "@/constants/messages";
import { ApiError } from "@/lib/api-error";
import { Button, Card, Input } from "@/features/ui";

import "@/styles/pages/_login.scss";

export default function ResetPassword() {
  const router = useRouter();
  const searchParams = useSearchParams();

  const token = searchParams.get("token");

  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState(false);
  const [successMessage, setSuccessMessage] = useState("");

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    setError("");

    if (!token) {
      setError(ErrorMessage.INVALID_OR_MISSING_RESET_LINK);
      return;
    }

    if (password !== confirmPassword) {
      setError(ErrorMessage.PASSWORDS_DO_NOT_MATCH);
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
    <main className="login-page">
      <Card as="section" className="login-card" variant="retro">
        <h1>Reset Password</h1>

        {success ? (
          <>
            <p>{successMessage}</p>

            <Button
              type="button"
              variant="primary"
              onClick={() => router.push(routes.login)}
            >
              Back to login
            </Button>
          </>
        ) : (
          <>
            <p>Enter your new password below.</p>

            <form onSubmit={handleSubmit} className="login-form">
              <label htmlFor="password">New password</label>

              <Input
                id="password"
                type="password"
                value={password}
                onChange={(event) => setPassword(event.target.value)}
                required
                minLength={8}
                autoComplete="new-password"
              />

              <label htmlFor="confirmPassword">Confirm new password</label>

              <Input
                id="confirmPassword"
                type="password"
                value={confirmPassword}
                onChange={(event) => setConfirmPassword(event.target.value)}
                required
                minLength={8}
                autoComplete="new-password"
              />

              {error && <p className="login-error">{error}</p>}

              <Button
                type="submit"
                variant="primary"
                disabled={loading || !token}
              >
                {loading ? "Updating..." : "Update password"}
              </Button>
            </form>

            <Link href={routes.forgotPassword} className="register-link">
              Request a new reset link
            </Link>
          </>
        )}
      </Card>
    </main>
  );
}
