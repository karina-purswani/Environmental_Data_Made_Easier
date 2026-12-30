# Environmental Awareness Web App

A responsive student group web application that makes environmental information understandable and actionable for ordinary citizens.

**Core concept:** Data → Understanding → Action.

> This application is an environmental awareness and information tool. It does not replace official environmental, meteorological, medical, or emergency authorities.

---

## 1. Project Overview and Purpose

Environmental readings are often scattered across public datasets and technical sources that can be hard for non-technical users to interpret. This web application aims to bring selected public environmental data and citizen-submitted observations together in one place—presenting readings through a clear dashboard, charts, an interactive map, plain-language explanations, and short, responsible suggestions.

Project specifications live in the repository root and act as the source of truth:
- `PRD.md` — Product requirements, goals, and scope
- `Architecture.md` — System architecture, data distinctions, and API principles
- `rules.md` — Code quality, data integrity, Git, and Windows 10 rules
- `phases.md` — Module-wise delivery plan and release workflow
- `design.md` — UI/UX design direction, accessibility, and colour tokens

---

## 2. Technology Stack

| Layer | Technology | Role |
|---|---|---|
| Frontend | React (JSX) + Vite + Tailwind CSS v4 (`@tailwindcss/vite`) | Responsive user interface |
| Backend | Python 3.12 + Django 5.2 LTS + Django REST Framework | Application logic and `/api/v1/` JSON API |
| Database | PostgreSQL 17 (`psycopg` 3 adapter) | Persistent relational storage via Django ORM |
| Charts | Chart.js | Planned trend visualisation |
| Maps | Leaflet | Planned interactive environmental map |
| Version Control | Git + GitHub | Team collaboration and module releases |

---

## 3. Prerequisites (Windows 10)

Install these tools before setting up the project on a fresh Windows 10 computer:

- **Git** — For cloning the repository and managing branches (`git --version`)
- **Python 3.12** — With the Windows Python Launcher (`py -3.12 --version`)
- **Node.js and npm** — Current LTS/stable release compatible with Vite (`node --version`, `npm.cmd --version`)
- **PostgreSQL 17** — Installed as a local Windows service, with `psql` and/or pgAdmin (`psql --version`)
- **Code editor / IDE** — Antigravity (or any preferred editor)

---

## 4. Project Directory Structure

```text
Environmental_Data_Made_Easier/
├── backend/
│   ├── .venv/                  # Local Python 3.12 virtual environment (gitignored)
│   ├── .env                    # Local backend secrets & DB config (gitignored)
│   ├── .env.example            # Template with placeholder variable names
│   ├── requirements.txt        # Pinned Python dependencies
│   ├── manage.py
│   ├── config/                 # Django project settings, WSGI/ASGI, root URLs
│   │   ├── settings.py
│   │   └── urls.py
│   ├── core/                   # Core app (health-check endpoint & shared utilities)
│   │   ├── urls.py
│   │   └── views.py
│   ├── locations/              # Saved locations model, admin, and read-only API
│   │   ├── admin.py
│   │   ├── apps.py
│   │   ├── migrations/
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── urls.py
│   │   └── views.py
│   └── environment/            # Models, services, validation, persistence, and APIs
│       ├── admin.py
│       ├── air_quality_validator.py
│       ├── apps.py
│       ├── management/
│       │   └── commands/
│       │       └── seed_environment.py
│       ├── migrations/
│       ├── models.py
│       ├── quality_classifier.py
│       ├── reading_urls.py
│       ├── reading_views.py
│       ├── serializers.py
│       ├── urls.py
│       ├── validation_rules.py
│       ├── views.py
│       ├── weather_validator.py
│       └── services/
│           ├── open_meteo_air_quality.py
│           ├── open_meteo_weather.py
│           └── persistence.py
├── frontend/
│   ├── node_modules/           # Local npm packages (gitignored)
│   ├── .env                    # Optional local frontend env file (gitignored)
│   ├── .env.example            # Template with VITE_API_BASE_URL
│   ├── index.html
│   ├── package.json
│   ├── package-lock.json
│   ├── vite.config.js
│   └── src/
│       ├── main.jsx
│       ├── index.css           # Tailwind CSS v4 entry and design tokens
│       ├── App.jsx
│       ├── components/
│       │   ├── Layout.jsx
│       │   └── StatusBadge.jsx
│       └── services/
│           ├── api.js
│           ├── environmentService.js
│           └── healthService.js
├── docs/
│   └── module-reports/         # Per-phase delivery reports
├── .gitignore
├── README.md
├── PRD.md
├── Architecture.md
├── rules.md
├── phases.md
└── design.md
```

Additional Django apps (such as `observations`, `campaigns`, `explanations`, and `accounts`) and frontend modules are added incrementally as their respective phases are implemented.

---

## 5. Clone the Repository

Open **Windows PowerShell** and clone the GitHub repository into a folder of your choice:

```powershell
git clone https://github.com/karina-purswani/Environmental_Data_Made_Easier.git
cd Environmental_Data_Made_Easier
```

Switch to `develop` (or the active phase branch assigned to you) before starting work:

```powershell
git checkout develop
```

---

## 6. PostgreSQL 17 Setup

Each team member runs their own local PostgreSQL 17 instance and sets their own local database password. Never share or commit real database credentials.

1. Confirm the PostgreSQL 17 service is running on Windows (default port `5432`).
   - You can check via **Services** (`services.msc`) for `postgresql-x64-17`.
2. Create the local database using **pgAdmin** or **psql**:
   ```powershell
   psql -U postgres -h 127.0.0.1 -p 5432
   ```
   Enter the `postgres` password you configured during PostgreSQL installation, then run:
   ```sql
   CREATE DATABASE environmental_awareness_db;
   \q
   ```

Default local connection values expected by `backend/.env.example`:
- **Database name:** `environmental_awareness_db`
- **User:** `postgres`
- **Host:** `127.0.0.1`
- **Port:** `5432`
- **Password:** Your own local PostgreSQL password (stored only in your local `backend/.env`)

---

## 7. Backend Setup (Python 3.12 + Django)

Run these commands in **Windows PowerShell** from the repository root:

```powershell
cd backend

# 1. Create the virtual environment with Python 3.12
py -3.12 -m venv .venv

# 2. Activate the virtual environment
.venv\Scripts\Activate.ps1

# 3. Upgrade pip and install dependencies
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

# 4. Create your local environment file from the template
Copy-Item .env.example .env
```

> **Note:** If PowerShell blocks script activation, do not weaken machine-wide execution policy. You can invoke the virtual environment's Python executable directly instead, e.g. `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` and `.\.venv\Scripts\python.exe manage.py migrate`.

### Configure `backend/.env`

Open `backend/.env` locally and replace the placeholder values with your own local settings:

| Variable | Example / Description |
|---|---|
| `DJANGO_SECRET_KEY` | Required non-empty local random string (Django fails fast with `ImproperlyConfigured` if empty) |
| `DJANGO_DEBUG` | `True` for local development (`False` in production) |
| `DJANGO_ALLOWED_HOSTS` | `127.0.0.1,localhost` |
| `DB_NAME` | `environmental_awareness_db` |
| `DB_USER` | `postgres` |
| `DB_PASSWORD` | Your own local PostgreSQL password |
| `DB_HOST` | `127.0.0.1` |
| `DB_PORT` | `5432` |
| `CORS_ALLOWED_ORIGINS` | `http://localhost:5173,http://127.0.0.1:5173` |

To generate a local `DJANGO_SECRET_KEY` using Python:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

### Run Django Migrations and Seed Reference Data

With PostgreSQL running and `backend/.env` configured:

```powershell
python manage.py migrate
python manage.py seed_environment
```

`seed_environment` is idempotent and creates/updates the 11 supported `EnvironmentalParameter` records (from `environment/validation_rules.py`) and 2 Open-Meteo `DataSource` records (`open-meteo-weather` and `open-meteo-air-quality`). It does not create sample locations, readings, or secrets.

*(Optional)* Create a local superuser account if you need access to Django Admin:

```powershell
python manage.py createsuperuser
```

---

## 8. Frontend Setup (React + Vite + Tailwind CSS v4)

Open **Windows PowerShell** from the repository root:

```powershell
cd frontend

# 1. Install npm dependencies
npm.cmd install

# 2. (Optional) Create your local frontend environment file
Copy-Item .env.example .env
```

> Use `npm.cmd` in Windows PowerShell if `npm.ps1` is blocked by execution policy.

`frontend/.env.example` contains:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

Each team member may keep the default or adjust `VITE_API_BASE_URL` in their own local `frontend/.env` if the backend runs on a different host or port.

---

## 9. Running the Application Locally

Start the backend and frontend in **two separate PowerShell terminals**.

### Terminal 1 — Backend (Django)

```powershell
cd path\to\Environmental_Data_Made_Easier\backend
.venv\Scripts\Activate.ps1
python manage.py runserver
```

*(Without activation: `.\.venv\Scripts\python.exe manage.py runserver`)*

### Terminal 2 — Frontend (Vite)

```powershell
cd path\to\Environmental_Data_Made_Easier\frontend
npm.cmd run dev
```

Additional frontend scripts defined in `frontend/package.json`:
- `npm.cmd run build` — Build the production bundle into `frontend/dist/`
- `npm.cmd run preview` — Preview the production build locally

---

## 10. Local Application and API URLs

| Service | Local URL |
|---|---|
| Frontend Web App (Vite) | `http://localhost:5173` |
| Backend Server (Django) | `http://127.0.0.1:8000` |
| Health-Check API | `http://127.0.0.1:8000/api/v1/health/` |
| Current Weather API | `http://127.0.0.1:8000/api/v1/environment/weather/?latitude=<lat>&longitude=<lon>` |
| Current Air Quality API | `http://127.0.0.1:8000/api/v1/environment/air-quality/?latitude=<lat>&longitude=<lon>` |
| Locations List API (read-only) | `http://127.0.0.1:8000/api/v1/locations/` |
| Stored Readings API (read-only) | `http://127.0.0.1:8000/api/v1/readings/` |
| Latest Readings API (read-only) | `http://127.0.0.1:8000/api/v1/readings/latest/?location=<location_id>` |
| Reading History API (read-only) | `http://127.0.0.1:8000/api/v1/readings/history/?location=<location_id>&parameter=<code>` |
| Django Admin | `http://127.0.0.1:8000/admin/` |

API endpoints are prefixed with `/api/v1/` (see `Architecture.md`).

- **Read-only stored data endpoints (Phase 04):**
  - `GET /api/v1/locations/` returns active saved locations ordered by `display_name` (paginated, 20 per page).
  - `GET /api/v1/readings/` excludes `quality_status=red` by default and excludes inactive locations/parameters; supports `location`, `parameter`, `category`, `quality_status` (`green`/`yellow`/`red`), `start_date`, `end_date`, and `page` (20 per page, newest first).
  - `GET /api/v1/readings/latest/?location=<id>` returns the newest `green`/`yellow` reading per active parameter for an active location.
  - `GET /api/v1/readings/history/?location=<id>&parameter=<code>` returns chronological (oldest-first) `green`/`yellow` readings for an active location and active parameter; supports optional `start_date`, `end_date`, and `page` (20 per page).
  - Internal `validation_notes` are never exposed through public APIs.

Future module endpoints will be documented as each phase is implemented.

---

## 11. Git Workflow and Branch Naming

- `main` — Stable, tested, guide-demonstration-ready releases only.
- `develop` — Integration branch where completed phase work is merged and tested.
- Phase branches — Created from `develop` for each module or phase (for example, `phase01`, `phase02`, and so on). Note that `phases.md` also outlines descriptive names such as `phase-01-project-setup` and `phase-02-data-collection`; always follow the active branch name agreed by the team on GitHub.

Typical workflow:
1. Pull the latest `develop` before starting work:
   ```powershell
   git checkout develop
   git pull origin develop
   ```
2. Create or switch to your assigned phase branch (e.g., `git checkout -b phase02`).
3. Make small, focused commits with descriptive messages, for example:
   - `feat(core): add health-check endpoint`
   - `fix(readings): handle missing timestamps`
   - `docs(readme): update local setup guide`
4. Push your branch and open a Pull Request into `develop`.
5. Review and test the integrated result before merging into `develop`.
6. Merge approved milestone releases from `develop` into `main` and tag them (e.g., `v0.1-project-setup`).

---

## 12. Contribution Guidelines and Security Precautions

### Security & Git Hygiene
- **Never commit `.env` files, passwords, API keys, tokens, or secret keys.** Root `.gitignore` ignores `.env` and `.env.*` while tracking `.env.example`.
- **Every team member must maintain their own local `.env` files and PostgreSQL credentials.** Never paste credentials into code, commit messages, PR descriptions, screenshots, or documentation.
- Do not commit Python virtual environments (`.venv/`), `node_modules/`, build outputs (`dist/`, `build/`), local SQLite files, uploaded media, or IDE folders (`.vscode/`, `.idea/`).
- Before committing, check `git status` and `git diff` to verify no secrets or unintended files are staged.
- Do not push unfinished work directly to `main` and do not force-push shared branches.

### Code & Data Integrity Rules
- Keep changes scoped to the assigned phase and follow the module boundaries in `Architecture.md` and `rules.md`.
- Always validate inputs on the backend (even when frontend validation exists).
- Ask the team before adding major new dependencies, changing the stack, or resolving conflicts between specification documents.
- Preserve units, locations, timestamps, data sources, and data origins when working with environmental records. Do not fabricate missing data or label delayed data as live.
- Update the relevant report under `docs/module-reports/` when completing a phase.
