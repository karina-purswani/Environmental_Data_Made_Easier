# Phase 01 — Project Setup and Foundation

**Branch:** `phase01` (note: `phases.md` lists `phase-01-project-setup`)  
**Status:** Implementation complete — manual verification completed by project owner (automated tests not yet executed)

---

## 1. Objective

Establish the Phase 01 repository foundation for the Environmental Awareness Web App:
- Clean `.gitignore` protecting secrets, virtual environments, `node_modules/`, and build artifacts.
- Minimal Python 3.12 + Django 5.2 LTS + Django REST Framework backend configured for PostgreSQL 17 and environment variables.
- Public health-check endpoint (`GET /api/v1/health/`) verifying database connectivity via `SELECT 1`.
- Minimal React + Vite + Tailwind CSS v4 frontend foundation using `design.md` colour tokens and displaying backend/database connection status.
- Windows-compatible setup documentation and Phase 01 module report.

---

## 2. Features and Infrastructure Implemented

### Repository hygiene
- Cleaned root `.gitignore` by removing accidental PowerShell here-string wrapper lines (`@'` and `'@ | Set-Content -Encoding UTF8 .gitignore`).
- Confirmed `.gitignore` excludes `.env`, `.env.*` (except `.env.example`), Python virtual environments/cache, `node_modules/`, build output, Django media/static/SQLite artifacts, IDE folders, and OS temporary files.

### Backend (`backend/`)
- Created Python 3.12 virtual environment at `backend/.venv/`.
- Scaffolded Django project `config` and minimal app `core`.
- Updated `backend/config/settings.py` to:
  - Load environment variables from `backend/.env` using `python-dotenv`.
  - Fail fast with `ImproperlyConfigured` if `DJANGO_SECRET_KEY` is missing or empty (no hardcoded secret key).
  - Read `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS`, and PostgreSQL connection settings from environment variables.
  - Configure PostgreSQL using `django.db.backends.postgresql` (powered by `psycopg` 3).
  - Register `rest_framework`, `corsheaders`, and `core` in `INSTALLED_APPS`.
  - Add `corsheaders.middleware.CorsMiddleware` before `CommonMiddleware`.
  - Set minimal DRF defaults (`JSONRenderer`, `BrowsableAPIRenderer` when `DEBUG=True`, `JSONParser`, `IsAuthenticatedOrReadOnly`, and `PageNumberPagination` with `PAGE_SIZE: 20`).
- Created `backend/.env.example` (placeholders) and local ignored `backend/.env` (using `CHANGE_ME` placeholders for `DJANGO_SECRET_KEY` and `DB_PASSWORD`).
- Implemented `GET /api/v1/health/` in `backend/core/views.py`:
  - Publicly accessible (`authentication_classes = []`, `permission_classes = [AllowAny]`).
  - Runs `SELECT 1` on Django's default database connection.
  - Catches `DatabaseError` without exposing credentials, host info, or exception details.
  - Returns JSON `{ status, database, timestamp }` (UTC ISO 8601) with HTTP `200` when connected and HTTP `503` when disconnected.
- Wired `core/urls.py` under `/api/v1/` in `config/urls.py`.

### Frontend (`frontend/`)
- Scaffolded React 19 (JSX) + Vite 8 + Tailwind CSS v4 (`@tailwindcss/vite`) inside `frontend/`.
- Added base design tokens from `design.md` in `frontend/src/index.css` using Tailwind v4 `@theme`:
  - `--color-primary: #14532d`
  - `--color-secondary: #16a34a`
  - `--color-background: #f8faf7`
  - `--color-surface: #ffffff`
  - `--color-text: #17211b`
  - `--color-muted: #647067`
  - `--color-warning: #d97706`
  - `--color-danger: #dc2626`
- Created `frontend/.env.example` with `VITE_API_BASE_URL=http://127.0.0.1:8000`.
- Created modular API layer using native `fetch` (`src/services/api.js` and `src/services/healthService.js`) with `AbortSignal` support and structured error handling (`ApiError`).
- Created reusable UI components (`src/components/Layout.jsx` and `src/components/StatusBadge.jsx`) pairing colours with accessible text labels (`role="status"`).
- Updated `src/App.jsx` to call `GET /api/v1/health/` on load and handle loading, success, network error, and HTTP `503` database-disconnected states with a retry button.

### Documentation
- Added root `README.md` with Windows 10 PowerShell setup instructions and branch workflow.
- Added this report at `docs/module-reports/phase-01-project-setup.md`.

---

## 3. Technologies and Dependencies Used

### Backend (`backend/requirements.txt`)
- Python `3.12.10`
- `Django==5.2.20` (5.2 LTS)
- `djangorestframework==3.18.3`
- `psycopg==3.3.11` (`psycopg-binary==3.3.11`)
- `django-cors-headers==4.9.0`
- `python-dotenv==1.2.4`
- Transitive packages: `asgiref==3.14.0`, `sqlparse==0.6.1`, `typing_extensions==4.16.0`, `tzdata==2026.6`

### Frontend (`frontend/package.json`)
- Node.js `v26.15.1` / npm `11.21.3` (environment used during setup)
- `react`: `^19.3.1`
- `react-dom`: `^19.3.1`
- `vite`: `^8.4.6`
- `@vitejs/plugin-react`: `^6.4.0`
- `tailwindcss`: `^4.3.5`
- `@tailwindcss/vite`: `^4.3.5`

### Database
- PostgreSQL `17.12` (configured for database `environmental_awareness_db` on `127.0.0.1:5432`)

---

## 4. Files and Modules Created / Updated

- **Updated:**
  - `.gitignore`
- **Created (Backend):**
  - `backend/requirements.txt`
  - `backend/.env.example`
  - `backend/.env` *(local only, gitignored)*
  - `backend/manage.py`
  - `backend/config/__init__.py`, `asgi.py`, `settings.py`, `urls.py`, `wsgi.py`
  - `backend/core/__init__.py`, `admin.py`, `apps.py`, `models.py`, `tests.py`, `urls.py`, `views.py`, `migrations/__init__.py`
- **Created (Frontend):**
  - `frontend/package.json`, `frontend/package-lock.json`
  - `frontend/vite.config.js`
  - `frontend/index.html`
  - `frontend/.env.example`
  - `frontend/src/main.jsx`
  - `frontend/src/index.css`
  - `frontend/src/App.jsx`
  - `frontend/src/components/Layout.jsx`
  - `frontend/src/components/StatusBadge.jsx`
  - `frontend/src/services/api.js`
  - `frontend/src/services/healthService.js`
- **Created (Documentation):**
  - `README.md`
  - `docs/module-reports/phase-01-project-setup.md`

Existing root specification files (`PRD.md`, `Architecture.md`, `rules.md`, `phases.md`, `design.md`) were not modified.

---

## 5. Current Project Structure

```text
Environmental_Project_Group/
├── backend/
│   ├── .env.example
│   ├── manage.py
│   ├── requirements.txt
│   ├── config/
│   └── core/
├── frontend/
│   ├── .env.example
│   ├── index.html
│   ├── package.json
│   ├── package-lock.json
│   ├── vite.config.js
│   └── src/
│       ├── App.jsx
│       ├── index.css
│       ├── main.jsx
│       ├── components/
│       └── services/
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

## 6. How to Run Locally (Windows PowerShell)

1. Ensure PostgreSQL 17 is running and database `environmental_awareness_db` exists.
2. Edit local `backend/.env` and replace `CHANGE_ME` values for `DJANGO_SECRET_KEY` and `DB_PASSWORD`.
3. Backend terminal:
   ```powershell
   cd backend
   .venv\Scripts\Activate.ps1
   python manage.py migrate
   python manage.py runserver
   ```
4. Frontend terminal:
   ```powershell
   cd frontend
   npm.cmd install
   npm.cmd run dev
   ```
5. Open `http://localhost:5173` in a browser to check the connection status, or inspect `http://127.0.0.1:8000/api/v1/health/` directly.

---

## 7. Testing Status and Known Limitations

### Testing / Verification Status

**Manual verification (completed and confirmed by the project owner):**
- Django migrations executed successfully.
- `GET /api/v1/health/` returned HTTP `200`.
- PostgreSQL 17 connection reported healthy.
- React frontend at `http://localhost:5173` successfully communicated with Django.
- Frontend displayed both **Backend API** and **PostgreSQL** as **Connected**.

**Automated testing and remaining checks (not yet executed):**
- Automated backend tests (`python manage.py test`), Django system checks (`manage.py check`), and frontend production build (`npm.cmd run build`) have **not** been executed.
- Manual verification of the disconnected/error states (network failure and HTTP `503` database-disconnected response) has not been recorded here.
- Note: Team members setting up a fresh local clone still need to replace the `CHANGE_ME` placeholders in their local `backend/.env`, run migrations, and verify both servers.

### Documentation / Process Discrepancies to Note
- The active Git branch is named `phase01`, while `phases.md` lists `phase-01-project-setup`.
- Existing specification documents live in the project root rather than inside `docs/`, as illustrated in `Architecture.md`. They were intentionally left in place.
- GitHub branch protection rules and Pull Request settings must be configured in the GitHub repository settings by the team.

### Features Deferred to Future Phases
- **Phase 02:** Environmental API/dataset provider selection and backend data collection services.
- **Phase 03:** Record validation and green/yellow/red data-quality checking logic.
- **Phase 04:** Domain PostgreSQL models (`Location`, `EnvironmentalParameter`, `DataSource`, `EnvironmentalReading`, etc.) and migrations.
- **Phase 05:** Environmental dashboard cards, location selection, `Chart.js` historical charts, and comparisons.
- **Phase 06:** Interactive `Leaflet` map with markers, details, and legend.
- **Phase 07:** Citizen observation submission form, validation, and optional photo upload.
- **Phase 08:** Admin review/moderation workflows.
- **Phase 09:** Plain-language explanations and responsible environmental tips.
- **Phase 10:** Simple campaigns, optional scoped awareness chatbot, integration testing, and deployment preparation.

*(Dependencies for deferred features — including `Chart.js`, `Leaflet`, routing libraries, ESLint, and image-handling packages — have not been installed yet.)*

---

## 8. Completion Summary for Project Guide Submission

Phase 01 establishes the clean, modular three-tier foundation for the Environmental Awareness Web App using **React + Vite + Tailwind CSS v4**, **Python 3.12 + Django 5.2 LTS + DRF**, and **PostgreSQL 17** configuration via environment variables. A working code path connects the frontend status page (`src/App.jsx` → `healthService.js` → `api.js`) to the backend health endpoint (`GET /api/v1/health/`), which verifies database connectivity with `SELECT 1` without exposing sensitive details.

All Phase 01 application files, dependency manifests, `.env.example` templates, and setup documentation are in place on branch `phase01`. Manual verification by the project owner confirmed that Django migrations succeeded, `GET /api/v1/health/` returned HTTP `200` with a healthy PostgreSQL 17 connection, and the React frontend at `http://localhost:5173` communicated with Django and displayed both **Backend API** and **PostgreSQL** as **Connected**. Automated tests have not been executed yet. Next steps before merging to `develop` and tagging `v0.1-project-setup`: capture guide-demo screenshots if needed, optionally add/run automated tests, review the Pull Request, and merge.
