# System Architecture
## Environmental Awareness Web App

**Architecture style:** Three-tier web application  
**Selected stack:** React + Tailwind CSS / Django REST Framework / PostgreSQL  
**Development environment:** Windows 10 + Antigravity + Git/GitHub

---

## 1. High-level architecture

```mermaid
flowchart TD
    U[Citizen / Admin] --> FE[React Web Frontend]
    FE -->|HTTPS JSON API| API[Django REST Framework]
    API --> AUTH[Authentication and Permissions]
    API --> VAL[Validation and Business Logic]
    API --> COL[External Data Collection Services]
    COL --> EXT[Selected Environmental APIs / Datasets]
    VAL --> DB[(PostgreSQL)]
    API --> DB
    DB --> PROC[Data Processing and Comparison]
    PROC --> API
    API --> FE
    FE --> MAP[Leaflet Map and Charts]
```

The frontend must communicate with the backend through API endpoints. The backend is responsible for validation, permissions, external API access and database operations.

## 2. Technology choices

| Layer | Technology | Purpose |
|---|---|---|
| Frontend | React with Vite | User interface |
| Styling | Tailwind CSS | Responsive styling |
| Backend | Python + Django | Application logic |
| API | Django REST Framework | JSON API |
| Database | PostgreSQL | Persistent relational data |
| Database integration | Django ORM | Models and migrations |
| Charts | Chart.js (or a compatible React wrapper) | Trend visualisation |
| Maps | Leaflet with React integration | Interactive map |
| Version control | Git + GitHub | Collaboration and module releases |
| IDE | Antigravity | Main development environment |

Use compatible, stable package versions at setup time and record the versions in the repository.

## 3. Backend application boundaries

Suggested Django apps (create only when needed):

- `accounts`: user-related functionality and permissions, if custom account behaviour is required.
- `locations`: saved locations and coordinates.
- `environment`: environmental parameters, readings, sources and validation.
- `observations`: citizen submissions and review status.
- `campaigns`: admin-created data-collection campaigns and participation.
- `explanations`: plain-language explanations and general tips.

Django Admin can provide the first admin workflow. Avoid building a separate custom admin frontend until requirements justify it.

## 4. Initial data model concepts

The final schema must be confirmed before implementation. Initial entities:

### Location
- id
- name/display_name
- latitude
- longitude
- optional administrative area
- created_at

### EnvironmentalParameter
- id
- code (for example temperature, humidity, rainfall, PM2.5)
- display_name
- unit
- description
- documented validation limits where appropriate

### DataSource
- id
- name
- source_type
- provider reference / endpoint identifier (do not store secrets here)
- attribution text
- documentation URL
- active status

### EnvironmentalReading
- id
- location
- parameter
- value
- unit
- recorded_at
- fetched_at
- data_source
- data_origin/category
- quality_status
- optional validation notes

### CitizenObservation
- id
- submitted_by (nullable only if anonymous submissions are explicitly supported)
- location
- parameter
- value
- unit
- observed_at
- comment
- optional image reference
- review_status
- quality_status
- submitted_at

### Campaign
- id
- title
- description
- start/end dates
- target parameter
- target area/location description
- status
- created_by

### Recommendation / ExplanationRule
- id
- parameter or condition
- applicable threshold/scale reference
- plain-language text
- suggested action
- source/reference for the rule

Use Django foreign keys and constraints where appropriate. Do not store credentials or private API keys in database seed data or source control.

## 5. Important data distinctions

Keep these concepts separate:

1. **Environmental condition:** what the reading says about the environment (for example, poor air quality).
2. **Data quality:** whether the record passed the application's checks (green/yellow/red).
3. **Data origin:** official station measurement, modeled/reanalysis data, forecast, public dataset or citizen observation.
4. **Freshness:** when the observation was recorded and when the app fetched it.

Never imply that a modeled forecast is a local physical sensor measurement. Never imply that a citizen observation is an official station reading.

## 6. API design principles

- Use `/api/v1/` as the initial API prefix.
- Return consistent JSON structures.
- Validate all input on the backend.
- Use appropriate HTTP status codes.
- Paginate list endpoints that may grow.
- Filter readings by location, parameter and time range.
- Do not expose secrets or internal stack traces.
- Document endpoints as modules are completed.

Illustrative endpoint groups (not implemented yet):

- `GET /api/v1/locations/`
- `GET /api/v1/readings/`
- `GET /api/v1/readings/latest/`
- `GET /api/v1/readings/history/`
- `GET /api/v1/observations/`
- `POST /api/v1/observations/`
- `GET /api/v1/campaigns/`

Final routes and request/response schemas must be documented when implemented.

## 7. External data flow

1. Backend requests data from the selected provider.
2. Provider response is parsed and mapped to the project's parameter/unit format.
3. Validation checks required fields, values, timestamps and location.
4. Store valid or reviewable records with source and quality metadata according to the validation policy.
5. Dashboard and map APIs return stored data with its origin and timestamp.
6. Frontend displays freshness and source details.

Do not call a provider from the browser if that would expose a private key. Provider selection is still an open decision.

## 8. Repository layout

```text
environmental-awareness-web-app/
├── frontend/
├── backend/
├── docs/
│   ├── PRD.md
│   ├── Architecture.md
│   ├── rules.md
│   ├── phases.md
│   ├── design.md
│   └── module-reports/
├── .gitignore
└── README.md
```

## 9. Local development ports (proposed)

- React/Vite frontend: `http://localhost:5173`
- Django development server: `http://127.0.0.1:8000`
- PostgreSQL: local database service, normally port `5432`

These are development defaults and may be changed if a conflict occurs.

## 10. Security and configuration

- Store local settings in ignored `.env` files.
- Commit `.env.example` with placeholder names only.
- Never commit real passwords, tokens, API keys or database credentials.
- Configure allowed hosts and CORS deliberately.
- Use Django permissions for protected operations.
- Do not trust frontend validation alone.
- Use HTTPS and secure settings for deployment.
