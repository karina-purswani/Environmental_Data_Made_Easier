# Phase 05 frontend review

Created local branch `phase05` from the clean `develop` checkout, following the requested naming convention over the longer name in phases.md. No commit, push, merge, backend edit, migration or data insertion.

## Routes and screenshots

- [/](phase05-images/home.jpg)
- [/login](phase05-images/login.jpg)
- [/register](phase05-images/register.jpg)
- [/forgot-password](phase05-images/forgot-password.jpg)
- [/reset-password](phase05-images/reset-password.jpg)
- [/verify-email](phase05-images/verify-email.jpg)
- [/dashboard](phase05-images/dashboard.jpg)
- [/weather](phase05-images/weather.jpg)
- [/air-quality](phase05-images/air-quality.jpg)
- [/locations](phase05-images/locations.jpg)
- [/history](phase05-images/history.jpg)
- [/data-quality](phase05-images/data-quality.jpg)
- [/data-sources](phase05-images/data-sources.jpg)
- [/about](phase05-images/about.jpg)
- [/account](phase05-images/account.jpg)
- [/status](phase05-images/status.jpg)
- [/missing](phase05-images/missing.jpg) demonstrates the 404 fallback

Mobile views include [home](phase05-images/home-mobile.jpg), [login](phase05-images/login-mobile.jpg) and [dashboard](phase05-images/dashboard-mobile.jpg). The location service returned zero active locations. [Dashboard with sample history](phase05-images/dashboard-demo.jpg) combines real current responses with a browser-only location and illustrative history. [Historical table](phase05-images/history-demo.jpg) uses synthetic records. No fixtures ship in the app. Screenshots precede a minor refresh icon contrast correction.

## Implementation

- Modified frontend/package.json and package-lock.json for Chart.js and Lucide React. React, Vite, Tailwind and the native fetch service remain in use.
- Modified frontend/src/App.jsx for pathname routing, sidebar, mobile drawer, guest menu, breadcrumb and fallback. Modified main.jsx to load the new theme.css. Direct URLs need an index.html fallback on production hosts.
- Added frontend/src/Health.jsx to retain the previous system status screen. Public.jsx contains the landing page, illustrated preview, feature links, help, footer, About and source cards.
- Added frontend/src/components/Scene.jsx for responsive SVG landscapes and security artwork. components/UI.jsx supplies Logo, Input with password visibility, Select, Badge, asynchronous loading, retry and empty states, and retry notifications.
- Added frontend/src/Auth.jsx for account forms, strength checks, profile, preferences, security, notifications and a native deletion dialog. Account screens validate locally. Login, registration, Google sign-in, password emails and updates, verified status, persistence, notifications, deletion and logout need backend support. No success or signed-in state is simulated. Terms and privacy documents are pending. Reset and verification screens have direct URLs pending email workflows.
- Added frontend/src/Environment.jsx for location selection, search, current metric cards and quality explanations. Selection persists in session storage. History.jsx provides UTC date filters, parameter and quality selection, Chart.js trends, statistics, first-to-last change and paged tables. Timestamps display in browser local time.
- Extended frontend/src/services/environmentService.js for paginated collections and latest readings. Very long date ranges can be slow because full-range analytics read every matching page. Refresh resets filters. No automatic collection or new persistence runs.

## GET integrations under /api/v1/

- health/ retains the backend and PostgreSQL status check.
- locations/ supplies active locations and coordinates.
- environment/weather/ and environment/air-quality/ supply modeled current values, units, source, observation and fetch times and response-level quality. AQI, health categories and separate freshness or completeness scores are unavailable.
- readings/latest/ supplies latest stored green/yellow quality per parameter. readings/history/ supplies chronological chart series. readings/ supports filtering and table results. Comparisons require matching location, parameter, source, origin, interval and unit. Red records can be inspected but are excluded from analysis.

## Verification

- npm.cmd run build and git diff --check passed. The frontend has no lint or test script.
- Django manage.py check passed. manage.py test discovered zero tests.
- Temporary Playwright checks loaded all listed URLs at 1366 and 375 px, checked required fields, visibility, password mismatch, delete dialog cancellation and mobile menu interaction. Navigation destinations were reviewed and opened directly. No unexpected page or console errors. The system status page was observed loading.
- Django returned HTTP 200 for locations and both current providers. With no saved locations, successful populated stored readings could only be exercised using browser interception. Tested loading, forced 503 and retry, two server pages of history, 10-row local pagination, chart counts and statistics. After fixing resize overflow the populated environmental routes passed width checks at 320, 390, 768, 920 and 1366 px. No physical device or screen reader tests.

## Run locally

Follow README.md for PostgreSQL, environment files, migrations and initial seed setup. With the existing configured environment, use two PowerShell terminals from the repository root.

```powershell
cd backend
.\.venv\Scripts\python.exe manage.py runserver
```

```powershell
cd frontend
npm.cmd ci
npm.cmd run dev
```

Open http://localhost:5173/ and choose Get Started. For populated views an administrator can add an active location in Django Admin. Stored trends require separately persisted compatible readings within the selected range. The current endpoints do not save records.
