# Job Matcher Frontend

The frontend is a Next.js application for job discovery, authentication, CV
upload, analytics, and matched-job results.

## Stack

- Next.js 16
- React 19
- TypeScript
- Sass
- pnpm
- ESLint

## Local setup

Copy the example environment file:

```bash
cp .env.example .env.local
```

In PowerShell, use:

```powershell
Copy-Item .env.example .env.local
```

Set `NEXT_PUBLIC_JOB_MATCHER_BACKEND_API_URL` to the FastAPI URL. The example
uses `http://127.0.0.1:8000` for local development. Use HTTPS for a deployed
backend.

Install dependencies and run the development server:

```bash
pnpm install
pnpm dev
```

Open `http://localhost:3000`.

## Scripts

```bash
pnpm dev      # Start the development server
pnpm lint     # Run ESLint
pnpm build    # Create a production build
pnpm start    # Serve a production build
```

## Structure

```text
src/
├── api/          Typed backend calls and the shared API client
├── app/          Next.js routes and layouts
├── components/   Reusable UI
├── config/       Runtime configuration
├── constants/    Shared user-facing messages
├── env/          Development, test and production API URL selection
├── lib/          Shared client utilities
├── types/        TypeScript contracts
└── validations/  Client-side validation
```

The `(pages)` directory under `src/app` is a Next.js route group and does not
appear in URLs. Current routes include `/`, `/home`, `/jobs`, `/cv`,
`/analytics`, `/profile`, `/login`, `/register`, `/forgot-password`,
`/reset-password`, and `/error`.

## Backend API and authentication

All backend requests should use the shared API client and typed functions in
`src/api/`. The client sends cookies and attaches the CSRF header to
state-changing requests. Keep frontend request types aligned with backend
schemas.

Email/password requests send credentials to the backend over the configured
API connection. The browser's own developer tools can display those outgoing
request bodies; this is expected. Production API traffic must use HTTPS.
Never store passwords, access tokens, or secrets in browser storage or logs.

## Validation

Run `pnpm lint` after frontend changes. Run `pnpm build` for changes affecting
routes, rendering, or production compilation. There is no separate test script
in `package.json`; use existing project tests when the change adds testable
behavior.
