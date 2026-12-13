"use client";

import { FormEvent, useState } from "react";
import Link from "next/link";

import { requestPasswordReset } from "@/api/auth";
import { routes } from "@/routes/routes";
import { ErrorMessage } from "@/constants/messages";
import { ApiError } from "@/lib/api-error";
import { Button, Card, Input } from "@/features/ui";

import "@/styles/pages/_login.scss";

export default function ForgotPassword() {
  const [email, setEmail] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState(false);
  const [successMessage, setSuccessMessage] = useState("");

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    setError("");
    setLoading(true);

    try {
      const response = await requestPasswordReset(email);
      setSuccessMessage(response.message);
      setSuccess(true);
    } catch (error) {
      console.error("Password reset request failed:", error);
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
        <h1>Forgot Password?</h1>

        {success ? (
          <>
            <p>{successMessage}</p>

            <Link href={routes.login} className="register-link">
              Back to login
            </Link>
          </>
        ) : (
          <>
            <p>Enter your email address to receive a password reset link.</p>

            <form onSubmit={handleSubmit} className="login-form">
              <label htmlFor="email">Email</label>

              <Input
                id="email"
                type="email"
                value={email}
                onChange={(event) => setEmail(event.target.value)}
                required
                autoComplete="email"
              />

              {error && <p className="login-error">{error}</p>}

              <Button type="submit" variant="primary" disabled={loading}>
                {loading ? "Sending..." : "Send reset link"}
              </Button>
            </form>

            <Link href={routes.login} className="register-link">
              Back to login
            </Link>
          </>
        )}
      </Card>
    </main>
  );
}
