# Job Matcher Backend

The backend is a FastAPI service for job discovery, authentication, CV analysis,
matching, and content delivery.

## Stack

- Python 3.12+
- FastAPI and Pydantic
- SQLAlchemy and PostgreSQL
- Redis for caching and rate limiting
- Gemini for CV and job analysis
- Pytest and Ruff

## Structure

```text
backend/
├── app/
│   ├── api/endpoints/   HTTP routes and request handling
│   ├── cache/           Redis-backed caches
│   ├── core/            Settings, security, messages and exceptions
│   ├── db/              SQLAlchemy engine and sessions
│   ├── ingestion/       Airtable ingestion and job normalization
│   ├── middleware/      Request logging, IDs and rate limiting
│   ├── models/          SQLAlchemy models
│   ├── repositories/    Database access
│   ├── schemas/         Request and response schemas
│   └── services/        Auth, CV, matching, analytics and integrations
├── alembic/             Database migration environment and revisions
├── config/              dev, test and prod settings
├── data/                Mock and local data
├── scripts/             Data and maintenance scripts
└── tests/               Pytest suite
```

## Local setup

From the repository root, copy and edit the example settings:

```bash
cp backend/.env.example backend/.env
```

In PowerShell, use:

```powershell
Copy-Item backend\.env.example backend\.env
```

Replace the Contentful and other integration placeholders with valid
development credentials. The backend reads `backend/.env`, then optionally
loads `backend/env/.env.<APP_ENV>` with override precedence. Never commit a
real `.env` file or production credentials.

Start local PostgreSQL and Redis from the repository root:

```bash
docker compose --env-file backend/.env up -d postgres redis
```

Create a Python environment and install development dependencies:

```bash
cd backend
python -m venv .venv
```

Activate the environment (`.\.venv\Scripts\Activate.ps1` in PowerShell or
`source .venv/bin/activate` on macOS/Linux), then run:

```bash
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

The API is served at `http://127.0.0.1:8000`; interactive documentation is at
`/docs` and `/redoc`.

## Configuration

`APP_ENV` selects `dev`, `test`, or `prod`. Application code should read
configuration through `app.core.config`.

Important settings in `.env`:

| Variable | Purpose |
| --- | --- |
| `DATABASE_URL` | SQLAlchemy PostgreSQL connection |
| `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` | Local Compose database |
| `REDIS_URL` | Redis connection for cache and rate limits |
| `SPACE_ID`, `ACCESS_TOKEN` | Contentful client configuration |
| `GEMINI_API_KEY` | Gemini-powered analysis |
| `CLIENT_ID`, `CLIENT_SECRET` | Google authentication configuration |
| `JWT_SECRET_KEY` | Signing key for access tokens; must be set in production |
| `CORS_ORIGINS`, `FRONTEND_URL` | Browser and email-link configuration |
| `RESEND_API_KEY` | Optional password-reset email delivery |

The Contentful client is initialized while the application modules load, so
valid Contentful configuration and network access may be required even when
working on another API area. Do not use production credentials for local
development or tests.

## Hourly Airtable job sync

The `Hourly Airtable jobs sync` GitHub Actions workflow runs the existing
`scripts.sync_jobs` entrypoint at the start of every hour (UTC). It can also be
started manually from the Actions tab. The job syncs Airtable jobs into
PostgreSQL and refreshes CV matches; it does not run database migrations.

Before enabling it, add these Actions secrets in the repository's
**Settings > Secrets and variables > Actions**:

| Secret | Value |
| --- | --- |
| `DATABASE_URL` | Render's external PostgreSQL connection URL |
| `REDIS_URL` | Production Redis connection URL |
| `GEMINI_API_KEY` | Gemini API key used to refresh CV matches |
| `SYNC_JWT_SECRET_KEY` | A dedicated random value for the production-required `JWT_SECRET_KEY`; the sync does not sign JWTs |

GitHub-hosted runners cannot resolve Render's internal database hostname.
Use the external database URL and ensure the database's network access settings
allow connections from GitHub-hosted runners. The workflow checks PostgreSQL
reachability before starting the sync. Airtable data is read from the existing
public shared view, so no Airtable API key is needed. Redis cache invalidation
is best effort; a sync failure, including a failed CV match refresh, fails the
Actions run.

The production config reads `DATABASE_URL` from the process environment.
`APP_ENV=prod` selects that config, but GitHub Actions does not inherit
environment variables or secrets from Render; provide the external URL as the
`DATABASE_URL` Actions secret.

## API areas

- `/jobs`: paginated job listings and job details.
- `/auth`: Google login, email/password login and registration, logout, and
  password reset.
- `/users`: authenticated user data.
- `/cv`: CV upload and candidate/match data.
- `/analytics`: public market insights and authenticated personal insights.
- `/content`: Contentful-backed page content and its webhook.

Responses follow the shared `BaseResponse` contract. Cookie-authenticated
state-changing requests use the CSRF cookie/header pair. Authentication
rate-limits fail closed when Redis is unavailable; the global limiter remains
fail open so Redis outages do not block unrelated browsing.

## Database changes

Alembic revisions belong in `alembic/versions`. Inspect the current migration
configuration and schema before changing models or applying a migration. Do not
use local initialization or reset scripts against a shared or production
database.

## Tests and lint

Run non-integration tests from `backend/`:

```bash
pytest -m "not integration"
```

Run integration tests separately only when the required services, network
access, and credentials are available:

```bash
pytest -m integration
```

Lint Python code with:

```bash
ruff check app tests
```

The test fixtures use an in-memory SQLite database for request tests. Some
application imports initialize external clients; configure safe test
credentials and avoid sending real CVs or secrets to external services.
