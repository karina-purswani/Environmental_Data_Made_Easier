# Phase 04 — Database and Storage

**Branch:** `phase04` (note: `phases.md` lists `phase-04-database`)  
**Status:** Implementation complete — migrations applied to PostgreSQL 17; automated tests not yet executed

---

## 1. Objective and Scope

Implement the Phase 04 PostgreSQL 17 storage layer through Django ORM and expose read-only DRF endpoints for locations and stored environmental readings, while keeping Phase 02–03 live-fetch endpoints and validation logic unchanged:
- Create the `locations` Django app (`Location` model) and register it in `INSTALLED_APPS`.
- Add `EnvironmentalParameter`, `DataSource`, and `EnvironmentalReading` models to the `environment` app.
- Configure Django Admin registrations for all four models.
- Generate and apply initial PostgreSQL 17 migrations.
- Add an idempotent `seed_environment` management command for the 11 supported parameters and 2 Open-Meteo data sources.
- Add a transactional persistence service (`environment/services/persistence.py`) preserving `NULL` values, `red`-quality records for auditability, and deduplication.
- Expose four read-only DRF endpoints (`/api/v1/locations/`, `/api/v1/readings/`, `/api/v1/readings/latest/`, `/api/v1/readings/history/`) without ever exposing `validation_notes`.

**Out of scope for Phase 04:** Wiring persistence automatically into `/api/v1/environment/` endpoints or scheduled ingestion jobs, dashboard UI and `Chart.js` charts (Phase 05), `Leaflet` map (Phase 06), citizen observations (Phase 07), custom admin moderation (Phase 08), plain-language explanations and tips (Phase 09), and campaigns/chatbot (Phase 10).

---

## 2. Database Architecture and Concept Separation

```mermaid
erDiagram
    Location ||--o{ EnvironmentalReading : "has"
    EnvironmentalParameter ||--o{ EnvironmentalReading : "measures"
    DataSource ||--o{ EnvironmentalReading : "provides"
```

All foreign keys on `EnvironmentalReading` use `on_delete=models.PROTECT` so historical readings cannot be accidentally deleted when removing a location, parameter, or data source.

Concept separation preserved in the schema:
- **Environmental condition:** Interpreted in Phase 09 from `value`, `unit`, and `parameter` — never stored inside `quality_status`.
- **Data quality:** Stored as `quality_status` (`green` / `yellow` / `red`), `quality_error_count`, `quality_warning_count`, and internal `validation_notes`.
- **Data origin:** Stored as `data_origin`, `data_origin_note`, and the `data_source` foreign key (`source_type` + `attribution_text`).
- **Freshness:** Not stored as a stale-status column; remains dynamically calculable from `recorded_at` and `fetched_at`.

---

## 3. Data Models

### `locations.Location` (`backend/locations/models.py`)
| Field | Type / Options | Notes |
|---|---|---|
| `id` | `BigAutoField(primary_key=True)` | Primary key |
| `name` | `CharField(max_length=150)` | Short location name |
| `display_name` | `CharField(max_length=255)` | Full readable label |
| `latitude` | `DecimalField(9, 6)` | Validators: `-90` to `90` |
| `longitude` | `DecimalField(9, 6)` | Validators: `-180` to `180` |
| `administrative_area` | `CharField(150, blank=True, default='')` | Optional area/state |
| `elevation_m` | `FloatField(null=True, blank=True)` | Optional elevation in metres |
| `is_active` | `BooleanField(default=True)` | Controls public visibility |
| `created_at` | `DateTimeField(auto_now_add=True)` | Creation timestamp |
| `updated_at` | `DateTimeField(auto_now=True)` | Last update timestamp |

- **Constraints:** `location_latitude_range` (`-90` to `90`), `location_longitude_range` (`-180` to `180`), `unique_location_coordinates` (`latitude`, `longitude`).
- **Index:** `idx_location_name` on `name` *(redundant `idx_location_coords` removed because `unique_location_coordinates` already indexes `(latitude, longitude)`)*.
- **Admin:** Registered as `LocationAdmin` with list display, filters (`is_active`, `administrative_area`), search, and read-only timestamps.

### `environment.EnvironmentalParameter` (`backend/environment/models.py`)
| Field | Type / Options | Notes |
|---|---|---|
| `id` | `BigAutoField(primary_key=True)` | Primary key |
| `code` | `CharField(max_length=50, unique=True)` | Matches `validation_rules.py` keys |
| `category` | `CharField(max_length=20)` | Choices: `weather`, `air_quality` |
| `display_name` | `CharField(max_length=100)` | Human-readable name |
| `unit` | `CharField(max_length=30)` | Canonical unit |
| `description` | `TextField(blank=True, default='')` | Description from validation rules |
| `min_valid_value` | `FloatField(null=True, blank=True)` | Descriptive physical lower bound only |
| `max_valid_value` | `FloatField(null=True, blank=True)` | Descriptive physical upper bound only |
| `integer_only` | `BooleanField(default=False)` | `True` for `weather_code` |
| `is_active` | `BooleanField(default=True)` | Controls public visibility |

- **Constraints:** `env_parameter_valid_category`, `env_parameter_min_lte_max`.
- **Index:** `idx_env_parameter_category` on `category`.
- **Note:** Stored range fields are descriptive metadata only and do not replace the authoritative Phase 03 rules in `validation_rules.py`.
- **Admin:** Registered as `EnvironmentalParameterAdmin`.

### `environment.DataSource` (`backend/environment/models.py`)
| Field | Type / Options | Notes |
|---|---|---|
| `id` | `BigAutoField(primary_key=True)` | Primary key |
| `slug` | `SlugField(max_length=50, unique=True)` | Unique source identifier |
| `name` | `CharField(max_length=120)` | Provider display name |
| `source_type` | `CharField(max_length=30)` | Choices: `public_api`, `public_dataset`, `official_station`, `citizen_submission` |
| `reference_url` | `URLField(blank=True, default='')` | Public URL only (no secrets/keys) |
| `attribution_text` | `TextField(blank=True, default='')` | Provider attribution |
| `documentation_url` | `URLField(blank=True, default='')` | Public docs URL |
| `is_active` | `BooleanField(default=True)` | Active status |
| `created_at` | `DateTimeField(auto_now_add=True)` | Creation timestamp |

- **Constraint:** `env_datasource_valid_source_type`.
- **Security:** No API keys, tokens, passwords, or secrets are stored in this model.
- **Admin:** Registered as `DataSourceAdmin`.

### `environment.EnvironmentalReading` (`backend/environment/models.py`)
| Field | Type / Options | Notes |
|---|---|---|
| `id` | `BigAutoField(primary_key=True)` | Primary key |
| `location` | `ForeignKey('locations.Location', on_delete=PROTECT)` | `related_name='readings'` |
| `parameter` | `ForeignKey(EnvironmentalParameter, on_delete=PROTECT)` | `related_name='readings'` |
| `data_source` | `ForeignKey(DataSource, on_delete=PROTECT)` | `related_name='readings'` |
| `value` | `FloatField(null=True, blank=True)` | Nullable so missing readings stay `NULL` |
| `unit` | `CharField(max_length=30)` | Snapshot at recording time |
| `data_origin` | `CharField(max_length=30)` | `modeled_forecast`, `modeled_data`, `public_dataset`, `official_station`, `citizen_observation` |
| `data_origin_note` | `CharField(max_length=255, blank=True, default='')` | Optional origin clarification |
| `quality_status` | `CharField(max_length=10)` | `green` (`Usable`), `yellow` (`Needs attention`), `red` (`Not for use`) |
| `quality_error_count` | `PositiveIntegerField(default=0)` | Count of error-severity issues |
| `quality_warning_count` | `PositiveIntegerField(default=0)` | Count of warning-severity issues |
| `validation_notes` | `JSONField(default=list, blank=True)` | Internal audit list; never exposed publicly |
| `recorded_at` | `DateTimeField()` | UTC observation timestamp |
| `fetched_at` | `DateTimeField()` | UTC retrieval timestamp |
| `interval_seconds` | `PositiveIntegerField(null=True, blank=True)` | Optional provider interval |
| `created_at` | `DateTimeField(auto_now_add=True)` | DB ingestion timestamp |

- **Constraints:** `unique_env_reading_per_source_time` (`location`, `parameter`, `data_source`, `recorded_at`), `env_reading_valid_quality_status`, `env_reading_valid_data_origin`.
- **Indexes:** `idx_reading_loc_param_time` (`location`, `parameter`, `-recorded_at`), `idx_reading_quality_time` (`quality_status`, `-recorded_at`), `idx_reading_source_time` (`data_source`, `-recorded_at`), `idx_reading_recorded_at` (`-recorded_at`).
- **Admin:** Registered as `EnvironmentalReadingAdmin` with `date_hierarchy = 'recorded_at'` and `list_select_related = ('location', 'parameter', 'data_source')`.

*Implementation note:* During migration generation, Python nested-class scoping caused a `NameError` for `SourceType.values`, `QualityStatus.values`, and `DataOrigin.values` inside `Meta.constraints`. Those three references were replaced with their identical value lists (`[QUALITY_GREEN, QUALITY_YELLOW, QUALITY_RED]` and matching literals) without changing any schema semantics.

---

## 4. Migrations and Idempotent Seed Command

### Migrations Applied (PostgreSQL 17)
- `backend/locations/migrations/0001_initial.py` — `Location` table, constraints, and `idx_location_name`.
- `backend/environment/migrations/0001_initial.py` *(depends on `locations.0001_initial`)* — `DataSource`, `EnvironmentalParameter`, and `EnvironmentalReading` tables, foreign keys, constraints, and indexes.

### `seed_environment` Command (`backend/environment/management/commands/seed_environment.py`)
```powershell
cd backend
.\.venv\Scripts\python.exe manage.py seed_environment
```
- Runs inside `@transaction.atomic` and uses `_upsert_record()` to report accurate `created`, `updated`, and `unchanged` counts on repeated runs without creating duplicates.
- Seeds all **11 `EnvironmentalParameter` records** directly from `VARIABLE_RULES_BY_CATEGORY` in `environment/validation_rules.py` (no duplicated validation thresholds):
  - Weather: `temperature`, `relative_humidity`, `precipitation`, `wind_speed`, `weather_code`
  - Air quality: `pm2_5`, `pm10`, `carbon_monoxide`, `nitrogen_dioxide`, `sulphur_dioxide`, `ozone`
- Seeds **2 `DataSource` records** reusing URLs and CC BY 4.0 attribution constants from the Phase 02 services:
  - `open-meteo-weather` (`public_api`, `https://api.open-meteo.com/v1/forecast`, docs `https://open-meteo.com/en/docs`)
  - `open-meteo-air-quality` (`public_api`, `https://air-quality-api.open-meteo.com/v1/air-quality`, docs `https://open-meteo.com/en/docs/air-quality-api`)
- Does **not** create sample `Location` rows, sample readings, or secrets.

---

## 5. Transactional Persistence Service

Implemented at `backend/environment/services/persistence.py` with no changes to Phase 02–03 contracts:

- **Public functions:**
  - `persist_environmental_readings(location, record, validation_result=None, *, reference_time=None)`
  - `persist_weather_readings(location, record, validation_result=None, *, reference_time=None)`
  - `persist_air_quality_readings(location, record, validation_result=None, *, reference_time=None)`
- **Exceptions:** `PersistenceError`, `PersistenceInputError`, `PersistenceConfigurationError`.
- **Behaviour:**
  - Requires an existing saved `Location` (`pk is not None`); never auto-creates locations.
  - Maps `weather` → `open-meteo-weather` and `air_quality` → `open-meteo-air-quality`, and maps supported parameter codes to seeded `EnvironmentalParameter` rows (unknown extra reading keys are skipped and returned in `skipped_unknown_parameters`).
  - Uses Phase 03 validators when `validation_result` is omitted; when `validation_result` is supplied, validates it is a `dict` with an `issues` list and rejects mismatched non-`None` `category` with `PersistenceInputError`.
  - Splits validation issues into record-level issues (attached to every reading) and `readings.<parameter>` issues (attached only to that parameter), then classifies each reading with `classify_issues()`.
  - Stores `green`, `yellow`, and **`red`** readings alike (for auditability) along with `quality_error_count`, `quality_warning_count`, and internal `validation_notes`.
  - Preserves missing/null/`bool`/non-numeric/non-finite values safely as `NULL` in PostgreSQL `FloatField` while retaining finite out-of-range numeric values (e.g., `-50.0`) for auditability.
  - Normalizes micro-sign variants in `unit` snapshot via `normalize_unit()`.
  - Runs inside `transaction.atomic()` using `EnvironmentalReading.objects.update_or_create()` keyed on `(location, parameter, data_source, recorded_at)` so repeated fetches update cleanly without duplicates.

---

## 6. Read-Only REST API Endpoints

All four endpoints are strictly read-only (`GET` only, `authentication_classes = []`, `permission_classes = [AllowAny]`), use `PageNumberPagination` with `page_size = 20` (except `latest/`, which returns one row per parameter), return consistent `{ "status": "ok", ... }` and `{ "status": "error", "error": { "code", "message", "details" } }` envelopes, and **never expose `validation_notes` or `reference_url`**.

| Method & Route | View / URL File | Behaviour & Filters |
|---|---|---|
| `GET /api/v1/locations/` | `locations.views.LocationListView` (`locations/urls.py`) | Active locations only (`is_active=True`), ordered by `('display_name', 'id')`. Exposes `id`, `name`, `display_name`, `latitude`, `longitude` (numeric JSON), `administrative_area`, `elevation_m`. Uses `LocationPagination` (`page_size = 20`). |
| `GET /api/v1/readings/` | `environment.reading_views.EnvironmentalReadingListView` (`environment/reading_urls.py`) | Active locations and active parameters only. Excludes `quality_status='red'` by default; supports optional `location` (positive ASCII int ID), `parameter` (code), `category` (`weather`/`air_quality`), `quality_status` (`green`/`yellow`/`red` — explicit `red` currently preserved), `start_date`, `end_date` (ISO 8601; date-only `end_date` extends to end of day; rejects `start_date > end_date`). Ordered newest first (`-recorded_at`, `-id`). `ReadingPagination` (`page_size = 20`). |
| `GET /api/v1/readings/latest/?location=<id>` | `environment.reading_views.LatestReadingsView` (`environment/reading_urls.py`) | Requires valid active `location` ID (`400` `INVALID_FILTERS`, `404` `LOCATION_NOT_FOUND`). Uses PostgreSQL `DISTINCT ON (parameter_id)` with `select_related()` to return the newest `green`/`yellow` reading per active parameter (`parameter_id`, `-recorded_at`, `-id`), sorted by `(category, code)`. |
| `GET /api/v1/readings/history/?location=<id>&parameter=<code>` | `environment.reading_views.ReadingHistoryView` (`environment/reading_urls.py`) | Requires valid active `location` ID and active `parameter` code (`400` `INVALID_FILTERS`, `404` `LOCATION_NOT_FOUND` / `PARAMETER_NOT_FOUND`). Supports optional `start_date` and `end_date` (ISO 8601). Excludes `red` by default, orders **oldest to newest** (`recorded_at`, `id`), and paginates (`page_size = 20`). |

Public reading objects (via `EnvironmentalReadingSerializer`) include: `id`, `value`, `unit`, `recorded_at`, `fetched_at`, `interval_seconds`, `data_origin`, `data_origin_note`, `quality_status`, `quality_label`, `quality_error_count`, `quality_warning_count`, nested `location`, nested `parameter` (`code`, `display_name`, `category`, `unit`), and nested `data_source` (`slug`, `name`, `source_type`, `attribution_text`, `documentation_url`).

---

## 7. Files Created and Modified

- **Created (`backend/locations/`):** `__init__.py`, `apps.py`, `models.py`, `admin.py`, `serializers.py`, `views.py`, `urls.py`, `tests.py`, `migrations/__init__.py`, `migrations/0001_initial.py`.
- **Created (`backend/environment/`):** `models.py`, `admin.py`, `serializers.py`, `reading_views.py`, `reading_urls.py`, `migrations/__init__.py`, `migrations/0001_initial.py`, `management/__init__.py`, `management/commands/__init__.py`, `management/commands/seed_environment.py`, `services/persistence.py`.
- **Modified:** `backend/config/settings.py` (registered `'locations'`), `backend/config/urls.py` (mounted `/api/v1/locations/` and `/api/v1/readings/`).
- **Documentation:** `docs/module-reports/phase-04-database.md` *(created)*, `README.md` *(updated with Phase 04 structure, seed command, and API endpoints)*.

Phase 02–03 services, validators, classifier, `environment/views.py`, `environment/urls.py`, `core/`, frontend files, and dependencies were not modified.

---

## 8. Verification Results, Investigation Notes, and Test-Data Cleanup

### Confirmed in Session
- **Migrations generated and reviewed:** `locations/migrations/0001_initial.py` and `environment/migrations/0001_initial.py` inspected for all four models, `PROTECT` foreign keys, constraints, and indexes.
- **Migrations applied to PostgreSQL 17:** `python manage.py migrate` reported `Applying locations.0001_initial... OK` and `Applying environment.0001_initial... OK`.
- **`python manage.py showmigrations`:** Confirmed `[X]` applied for `admin`, `auth`, `contenttypes`, `environment` (`0001_initial`), `locations` (`0001_initial`), and `sessions` (`core`: no migrations).
- **Read-only code review completed:** Verified read-only views, `validation_notes` exclusion, `red` exclusion by default, and applied all five targeted refinements (active location/parameter filtering, `INVALID_FILTERS` consistency, precomputed `validation_result` category check, explicit `LocationPagination`).

### Controlled Persistence Investigation Finding
During owner-run controlled persistence testing with `persist_air_quality_readings()`, passing a record with `pm2_5: -50` and five valid values produced `value=None` and `quality_status='red'` across all six rows. Read-only inspection confirmed **no bug** in `air_quality_validator.py`, `quality_classifier.py`, `_split_issues_by_parameter()`, or `_coerce_storable_value()`:
- That outcome occurs when `record['readings'][code]` values are passed as flat numbers rather than Phase 02 object entries (`{"value": <number>, "unit": "µg/m³"}`), causing `persistence.py` to read `raw_value = None` and `validation_rules.py` to emit `INVALID_READING_STRUCTURE` (`error`) on every parameter.
- With the documented `{"value": ..., "unit": ...}` reading shape, only the out-of-range `pm2_5` entry stores `value=-50.0` with `quality_status='red'`, while valid pollutant entries remain numeric with `quality_status='green'`.

### Automated Testing & Pending Manual Checks
- **Not executed:** Automated unit/integration tests (`python manage.py test`) have **not** been run.
- **Owner confirmation required before merge/tag:** Re-verify `GET /api/v1/locations/`, `/api/v1/readings/`, `/api/v1/readings/latest/`, `/api/v1/readings/history/`, and `seed_environment` idempotency against the refined code, and verify `red` exclusion and `400`/`404`/`405` responses.

### Test-Data Cleanup Guidance
Because foreign keys on `EnvironmentalReading` use `on_delete=models.PROTECT`, delete any temporary test `EnvironmentalReading` rows **before** deleting their temporary test `Location` (via Django Admin or a targeted ORM command in `manage.py shell`):
- Remove only the temporary test readings and test `Location`.
- Keep the seeded `EnvironmentalParameter` (11 rows) and `DataSource` (2 rows) records intact.
- Confirm cleanup has been completed before merging `phase04` into `develop` or tagging `v0.4-database`.

---

## 9. Completion Summary and Next Steps

Phase 04 implements the complete PostgreSQL 17 relational schema (`Location`, `EnvironmentalParameter`, `DataSource`, `EnvironmentalReading`), applied initial migrations, idempotent seeding (`seed_environment`), transactional deduplicated persistence (`services/persistence.py`), and four read-only DRF endpoints (`/api/v1/locations/`, `/api/v1/readings/`, `/api/v1/readings/latest/`, `/api/v1/readings/history/`) while preserving all Phase 02–03 behaviour and concept separation.

**Known limitations / deferred work:**
- Automated ingestion/scheduling connecting Open-Meteo collection to `persistence.py` is not yet wired.
- Public `?quality_status=red` explicit filtering on `GET /api/v1/readings/` is intentionally preserved for now; review access policy in Phase 08 (Admin Panel & Moderation).
- `Location` / reading UI, dashboard cards, historical comparison charts (`Chart.js`), and interactive maps (`Leaflet`) remain deferred to Phases 05–06.
- Branch naming note: active Git branch is `phase04`, while `phases.md` lists `phase-04-database`.
