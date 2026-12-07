"use client";

import { FormEvent, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import Link from "next/link";

import { resetPassword } from "@/api/auth";
import { routes } from "@/routes/routes";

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

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    setError("");

    if (!token) {
      setError("Invalid or missing reset link.");
      return;
    }

    if (password !== confirmPassword) {
      setError("Passwords do not match.");
      return;
    }

    setLoading(true);

    try {
      await resetPassword(token, password);
      setSuccess(true);
    } catch (error) {
      console.error("Password reset failed:", error);
      setError(
        "The reset link is invalid or expired. Please request a new one.",
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="login-page">
      <section className="login-card">
        <h1>Reset Password</h1>

        {success ? (
          <>
            <p>Your password has been successfully updated.</p>

            <button
              type="button"
              className="login-button"
              onClick={() => router.push(routes.login)}
            >
              Back to login
            </button>
          </>
        ) : (
          <>
            <p>Enter your new password below.</p>

            <form onSubmit={handleSubmit} className="login-form">
              <label htmlFor="password">New password</label>

              <input
                id="password"
                type="password"
                value={password}
                onChange={(event) => setPassword(event.target.value)}
                required
                minLength={8}
                autoComplete="new-password"
              />

              <label htmlFor="confirmPassword">Confirm new password</label>

              <input
                id="confirmPassword"
                type="password"
                value={confirmPassword}
                onChange={(event) => setConfirmPassword(event.target.value)}
                required
                minLength={8}
                autoComplete="new-password"
              />

              {error && <p className="login-error">{error}</p>}

              <button
                type="submit"
                className="login-button"
                disabled={loading || !token}
              >
                {loading ? "Updating..." : "Update password"}
              </button>
            </form>

            <Link href={routes.forgotPassword} className="register-link">
              Request a new reset link
            </Link>
          </>
        )}
      </section>
    </main>
  );
}
