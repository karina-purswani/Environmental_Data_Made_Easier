# Environmental Awareness Web App

A student group web application designed to make environmental data understandable and actionable for ordinary citizens.

**Core concept:** Data → Understanding → Action.

> This application is an environmental awareness and information tool. It does not replace official environmental, meteorological, medical, or emergency authorities.

---

## Project Overview

The Environmental Awareness Web App brings together environmental data from public APIs/datasets and citizen-submitted observations, presenting them through dashboard cards, trend charts, an interactive map, plain-language explanations, and short, responsible suggestions.

Project specifications live in the repository root:
- `PRD.md` — Product requirements and scope
- `Architecture.md` — System architecture and API principles
- `rules.md` — Engineering, data integrity, Git, and Windows 10 rules
- `phases.md` — Module-wise delivery plan and GitHub workflow
- `design.md` — UI/UX design direction and palette tokens

---

## Technology Stack

| Layer | Technology | Status in Phase 01 |
|---|---|---|
| Frontend | React 19 (JSX) + Vite 8 + Tailwind CSS v4 (`@tailwindcss/vite`) | Scaffolded with health-check UI |
| Backend | Python 3.12 + Django 5.2 LTS + Django REST Framework | Scaffolded with `/api/v1/health/` |
| Database | PostgreSQL 17 (`psycopg` 3 adapter) | Settings configured via env vars |
| Charts | Chart.js | Planned (Phase 05 — not installed yet) |
| Maps | Leaflet | Planned (Phase 06 — not installed yet) |
| Version Control | Git + GitHub | Active (`main`, `develop`, `phase01`) |

---

## Folder Structure

```text
Environmental_Project_Group/
├── backend/
│   ├── .venv/                  # Local Python 3.12 virtual environment (gitignored)
│   ├── .env                    # Local environment variables (gitignored)
│   ├── .env.example            # Template for backend environment variables
│   ├── requirements.txt        # Pinned Python dependencies
│   ├── manage.py
│   ├── config/                 # Django project settings and root URLs
│   │   ├── __init__.py
│   │   ├── asgi.py
│   │   ├── settings.py
│   │   ├── urls.py
│   │   └── wsgi.py
│   └── core/                   # Shared backend app (Phase 01 health check)
│       ├── __init__.py
│       ├── admin.py
│       ├── apps.py
│       ├── migrations/
│       │   └── __init__.py
│       ├── models.py
│       ├── tests.py
│       ├── urls.py
│       └── views.py
├── frontend/
│   ├── node_modules/           # Local npm packages (gitignored)
│   ├── .env.example            # Template for frontend environment variables
│   ├── index.html
│   ├── package.json
│   ├── package-lock.json
│   ├── vite.config.js
│   └── src/
│       ├── main.jsx
│       ├── index.css           # Tailwind CSS v4 + design.md theme tokens
│       ├── App.jsx             # Phase 01 connection-status view
│       ├── components/
│       │   ├── Layout.jsx
│       │   └── StatusBadge.jsx
│       └── services/
│           ├── api.js
│           └── healthService.js
├── docs/
│   └── module-reports/
│       └── phase-01-project-setup.md
├── .gitignore
├── README.md
├── PRD.md
├── Architecture.md
├── rules.md
├── phases.md
└── design.md
```

---

## Windows 10 Setup Prerequisites

- **Python 3.12** (accessible via `py -3.12` / `py`)
- **Node.js and npm** (detected in setup environment: Node `v26.15.1`, npm `11.21.3`)
- **PostgreSQL 17** (local service running on port `5432`, with `psql` or pgAdmin available)
- **Git**

---

## Environment Variables

Never commit real `.env` files, passwords, or secret keys. Root `.gitignore` excludes `.env` and `.env.*` while keeping `.env.example` tracked.

### Backend (`backend/.env`)

Copy `backend/.env.example` to `backend/.env` and replace the placeholder values locally:

```powershell
Copy-Item backend\.env.example backend\.env
```

Variables in `backend/.env.example`:
- `DJANGO_SECRET_KEY` — Required non-empty local Django secret key (Django raises `ImproperlyConfigured` if missing or empty)
- `DJANGO_DEBUG` — `True` for local development (`False` in production)
- `DJANGO_ALLOWED_HOSTS` — Comma-separated hosts, e.g. `127.0.0.1,localhost`
- `DB_NAME` — `environmental_awareness_db`
- `DB_USER` — `postgres`
- `DB_PASSWORD` — Your local PostgreSQL password (never commit this)
- `DB_HOST` — `127.0.0.1`
- `DB_PORT` — `5432`
- `CORS_ALLOWED_ORIGINS` — `http://localhost:5173,http://127.0.0.1:5173`

### Frontend (`frontend/.env`)

Optional if using the default backend URL (`http://127.0.0.1:8000`). To configure explicitly:

```powershell
Copy-Item frontend\.env.example frontend\.env
```

Variable in `frontend/.env.example`:
- `VITE_API_BASE_URL` — `http://127.0.0.1:8000`

---

## PostgreSQL 17 Database Configuration

Create the local database if it does not already exist (using `psql` or pgAdmin):

```sql
CREATE DATABASE environmental_awareness_db;
```

Default local connection parameters expected by `backend/.env`:
- **Database:** `environmental_awareness_db`
- **User:** `postgres`
- **Host:** `127.0.0.1`
- **Port:** `5432`
- **Password:** Set locally in `backend/.env` as `DB_PASSWORD`

---

## Backend Setup and Run (PowerShell)

```powershell
cd backend

# 1. Create the virtual environment (skip if backend\.venv already exists)
py -3.12 -m venv .venv

# 2. Activate the virtual environment
.venv\Scripts\Activate.ps1

# 3. Install pinned dependencies
python -m pip install -r requirements.txt

# 4. Run Django default migrations (after configuring backend\.env and PostgreSQL)
python manage.py migrate

# 5. Start the development server
python manage.py runserver
```

> If PowerShell blocks script activation, run `backend\.venv\Scripts\python.exe` directly for `pip`/`manage.py` commands instead of weakening machine-wide execution policy.

---

## Frontend Setup and Run (PowerShell)

Open a second PowerShell terminal:

```powershell
cd frontend

# 1. Install dependencies
npm.cmd install

# 2. Start the Vite development server
npm.cmd run dev
```

Available npm scripts in `frontend/package.json`:
- `npm.cmd run dev` — Start Vite dev server
- `npm.cmd run build` — Build production bundle
- `npm.cmd run preview` — Preview built bundle locally

---

## Local URLs

| Service | URL |
|---|---|
| Frontend (Vite) | `http://localhost:5173` |
| Backend dev server (Django) | `http://127.0.0.1:8000` |
| Health-check API | `http://127.0.0.1:8000/api/v1/health/` |
| Django Admin | `http://127.0.0.1:8000/admin/` |

### Health-Check Endpoint Response

`GET /api/v1/health/` is publicly accessible (no authentication required) and runs `SELECT 1` against PostgreSQL:

- **HTTP `200 OK`** (database connected):
  ```json
  {
    "status": "healthy",
    "database": "connected",
    "timestamp": "2026-12-24T12:00:00.000000+00:00"
  }
  ```
- **HTTP `503 Service Unavailable`** (database disconnected):
  ```json
  {
    "status": "unhealthy",
    "database": "disconnected",
    "timestamp": "2026-12-24T12:00:00.000000+00:00"
  }
  ```

---

## Git Branch Workflow

- `main` — Stable, tested, demonstration-ready releases only.
- `develop` — Integration branch for completed phase work.
- Phase branches — Created from `develop` for each phase (currently working on `phase01`; `phases.md` also documents the `phase-XX-*` naming convention such as `phase-01-project-setup`).

Standard flow:
1. Pull the latest `develop`.
2. Work on the assigned phase branch.
3. Use clear commit messages (for example, `feat(core): add health-check endpoint`).
4. Push the phase branch and open a Pull Request into `develop`.
5. Test the integrated result before merging into `develop`.
6. Merge approved guide-ready milestones into `main` and create release tags (e.g., `v0.1-project-setup`).

Do not push unfinished work directly to `main`, do not force-push shared branches, and never commit `.env`, `.venv/`, `node_modules/`, build output, or local IDE files.

---

## Current Project Status

**Phase 01 (Project Setup and Foundation)** scaffolding and initial health-check implementation are in place on branch `phase01`. Automated tests, Django migrations, frontend builds, and end-to-end manual verification have **not** yet been executed or recorded.
