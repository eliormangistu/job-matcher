# Job Matcher

Job Matcher is a full-stack application that helps candidates find relevant
technology roles by analyzing CVs and comparing candidate profiles with job
requirements.

## What it does

- Ingests and normalizes job listings from Airtable.
- Serves job search and detail APIs from FastAPI.
- Accepts CV uploads, extracts candidate profiles with Gemini, and ranks jobs.
- Supports Google sign-in and email/password authentication.
- Uses PostgreSQL for application data and Redis for caching and rate limits.

## Architecture

```text
Airtable ──> Backend ingestion ──> PostgreSQL ──> FastAPI ──> Next.js frontend
                                                   ↕
                                                 Redis

Browser ──> CV API ──> CV analysis / matching services ──> ranked job matches
```

## Repository layout

```text
backend/     FastAPI API, services, ingestion, database models and tests
frontend/    Next.js application
docker-compose.yml   Local PostgreSQL and Redis services
.cursor/     Project-level Cursor rules
```

## Local development

### Prerequisites

- Python 3.12+
- Node.js and pnpm (the package manager version is declared in
  `frontend/package.json`)
- Docker Desktop

### Configure and start the backend

Copy the example configuration, then replace the integration placeholders with
valid credentials:

```bash
cp backend/.env.example backend/.env
```

In PowerShell, use:

```powershell
Copy-Item backend\.env.example backend\.env
```

Start PostgreSQL and Redis from the repository root:

```bash
docker compose --env-file backend/.env up -d postgres redis
```

Install the backend dependencies and start the API:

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

The API and interactive docs are available at `http://127.0.0.1:8000` and
`http://127.0.0.1:8000/docs`.

### Configure and start the frontend

In another terminal:

```bash
cp frontend/.env.example frontend/.env.local
```

In PowerShell, create the frontend environment file with:

```powershell
Copy-Item frontend\.env.example frontend\.env.local
```

Then start the frontend:

```bash
cd frontend
pnpm install
pnpm dev
```

The app is available at `http://localhost:3000`. Set
`NEXT_PUBLIC_JOB_MATCHER_BACKEND_API_URL` to the backend URL when using a
different local or deployed API. Production API URLs must use HTTPS.

## Validation

Run backend tests and lint from `backend/`:

```bash
pytest -m "not integration"
ruff check app tests
```

Run frontend validation from `frontend/`:

```bash
pnpm lint
pnpm build
```

Tests that use external integrations require the relevant services and
credentials. Keep real secrets in local environment files; never commit them.

## More information

- [Backend setup and development](backend/README.md)
- [Frontend setup and development](frontend/README.md)
