# Phase 02 — Environmental Data Collection

**Branch:** `phase02` (note: `phases.md` lists `phase-02-data-collection`)  
**Status:** Implementation complete — pending automated testing and manual verification

---

## 1. Objective and Scope

Implement the Phase 02 environmental data collection layer by integrating Open-Meteo's public Weather and Air Quality APIs through the Django backend and exposing standardized, validated read endpoints for the frontend:
- Reusable Python standard-library service modules for Open-Meteo Weather and Air Quality data (no new packages).
- Public Django REST Framework `GET` endpoints under `/api/v1/environment/` with consistent success and error JSON envelopes.
- Reusable frontend API service functions calling the new backend endpoints via the existing native `fetch` utility.

**Out of scope for Phase 02:** Data persistence in PostgreSQL (Phase 04), record validation/quality status engine (`Green`/`Yellow`/`Red`, Phase 03), dashboard UI and `Chart.js` charts (Phase 05), `Leaflet` map (Phase 06), location detection/search, citizen observations, admin workflows, explanations/tips, and campaigns/chatbot.

---

## 2. Open-Meteo API Integrations

Both integrations use **Python standard library only** (`urllib.request`, `urllib.parse`, `urllib.error`, `json`, `datetime`, `math`, `typing`) with a default timeout of `10.0` seconds and `timezone=UTC`.

### Weather API (`open_meteo_weather.py`)
- **Endpoint:** `https://api.open-meteo.com/v1/forecast`
- **Source identifier:** `open-meteo`
- **Data origin:** `modeled_forecast` (modeled/forecast weather data, not direct local physical station measurements)
- **Attribution:** `Weather data by Open-Meteo.com (CC BY 4.0)`
- **Requested units:** `temperature_unit=celsius`, `wind_speed_unit=kmh`, `precipitation_unit=mm`, `timezone=UTC`
- **Current variables fetched:**
  - `temperature_2m` → `readings.temperature` (`°C`)
  - `relative_humidity_2m` → `readings.relative_humidity` (`%`)
  - `precipitation` → `readings.precipitation` (`mm`)
  - `wind_speed_10m` → `readings.wind_speed` (`km/h`)
  - `weather_code` → `readings.weather_code` (`wmo code`)

### Air Quality API (`open_meteo_air_quality.py`)
- **Endpoint:** `https://air-quality-api.open-meteo.com/v1/air-quality`
- **Source identifier:** `open-meteo`
- **Data origin:** `modeled_data` (modeled atmospheric composition data, not direct local monitoring-station measurements)
- **Attribution:** `Air quality data by Open-Meteo.com (CC BY 4.0)`
- **Requested timezone:** `UTC`
- **Current variables fetched:**
  - `pm2_5` → `readings.pm2_5` (`µg/m³`)
  - `pm10` → `readings.pm10` (`µg/m³`)
  - `carbon_monoxide` → `readings.carbon_monoxide` (`µg/m³`)
  - `nitrogen_dioxide` → `readings.nitrogen_dioxide` (`µg/m³`)
  - `sulphur_dioxide` → `readings.sulphur_dioxide` (`µg/m³`)
  - `ozone` → `readings.ozone` (`µg/m³`)

*Note on units and missing values:* Both services prefer the unit strings reported by Open-Meteo in `current_units` (falling back to the documented unit only if omitted) and preserve missing/unavailable values as `null` (`None`) without fabricating replacements.

---

## 3. Backend Modules and Django Endpoints

### Service Modules (`backend/environment/services/`)
- `open_meteo_weather.py`:
  - Public function: `fetch_current_weather(latitude, longitude, *, timeout=10.0)`
  - Exceptions: `WeatherServiceError` (base), `WeatherInputError`, `WeatherTimeoutError`, `WeatherAPIError`, `WeatherInvalidResponseError`
  - Shared helpers reused by the air-quality module: `DEFAULT_TIMEOUT_SECONDS`, `SOURCE_NAME`, `USER_AGENT`, `_validate_coordinate`, and `_normalize_timestamp`
- `open_meteo_air_quality.py`:
  - Public function: `fetch_current_air_quality(latitude, longitude, *, timeout=10.0)`
  - Exceptions: `AirQualityServiceError` (base), `AirQualityInputError`, `AirQualityTimeoutError`, `AirQualityAPIError`, `AirQualityInvalidResponseError`
- `__init__.py`: Re-exports both public functions, API URL constants, and exception classes.

### Django REST Framework Endpoints (`backend/environment/`)
Both endpoints are implemented as DRF `APIView` classes (`authentication_classes = []`, `permission_classes = [AllowAny]`), wired via `backend/environment/urls.py` and mounted under `/api/v1/environment/` in `backend/config/urls.py`:

| Method | Route | View | Description |
|---|---|---|---|
| `GET` | `/api/v1/environment/weather/?latitude=<lat>&longitude=<lon>` | `CurrentWeatherView` | Returns current modeled/forecast weather data |
| `GET` | `/api/v1/environment/air-quality/?latitude=<lat>&longitude=<lon>` | `CurrentAirQualityView` | Returns current modeled air-quality data |

*(Example query parameters: `?latitude=19.9975&longitude=73.7898`. The existing `/api/v1/health/` endpoint was not modified.)*

---

## 4. Frontend Environment Service Functions

Updated `frontend/src/services/` without adding dependencies or building UI components:
- **`api.js`:** Extended `ApiError` backwards-compatibly with optional `code` and `details` fields. Non-OK responses now extract `data.error.message`, `data.error.code`, and `data.error.details` from the standardized backend error envelope (falling back cleanly to `Request failed with status <status>.`).
- **`environmentService.js`:** Added two reusable `async` functions using the existing `apiRequest` helper and `VITE_API_BASE_URL` configuration (no hardcoded base URLs or coordinates):
  - `fetchCurrentWeather(latitude, longitude, options = {})`
  - `fetchCurrentAirQuality(latitude, longitude, options = {})`
  - Validates coordinates before sending requests (throwing `ApiError` with `status: 400`, `code: 'INVALID_COORDINATES'`, and field `details` when invalid).
  - Supports passing `fetch` options such as `AbortController` `signal` and returns parsed JSON responses.

---

## 5. Standardized Response Structure and Attribution

### Success Response (HTTP `200 OK`)
Both endpoints return the same top-level envelope:

```json
{
  "status": "ok",
  "category": "weather",
  "source": "open-meteo",
  "data_origin": "modeled_forecast",
  "data_origin_note": "Modeled/forecast weather data from Open-Meteo, not direct local physical station measurements.",
  "attribution": "Weather data by Open-Meteo.com (CC BY 4.0)",
  "location": {
    "latitude": 19.9975,
    "longitude": 73.7898,
    "requested_latitude": 19.9975,
    "requested_longitude": 73.7898,
    "elevation": 560.0
  },
  "observed_at": "2026-12-29T09:45:00+00:00",
  "fetched_at": "2026-12-29T09:50:12.345678+00:00",
  "timezone": "GMT",
  "interval_seconds": 900,
  "readings": {
    "temperature": { "value": 24.5, "unit": "°C" }
  }
}
```

For air quality, `category` is `"air_quality"`, `data_origin` is `"modeled_data"`, `data_origin_note` states `"Modeled atmospheric composition data from Open-Meteo, not direct local monitoring-station measurements."`, and `attribution` is `"Air quality data by Open-Meteo.com (CC BY 4.0)"`.

### Modeled-Data Limitations
- Open-Meteo `/v1/forecast` and `/v1/air-quality` return **modeled** grid estimates, not direct physical sensor/monitoring-station readings.
- Values may differ from local ground-station measurements due to spatial resolution and model updates.
- Timestamps (`observed_at` from the provider and `fetched_at` from the backend) are kept separate so data freshness is not misrepresented as "live".
- Attribution to Open-Meteo (`CC BY 4.0`) must be displayed wherever these values are shown in future UI phases.

---

## 6. Error Handling and Validation

### Coordinate Validation
Both backend views (`_extract_coordinates`) and frontend service functions (`buildCoordinateQuery`) enforce identical rules:
- `latitude` and `longitude` are both required and must be non-empty.
- Values must be numeric (rejects booleans and non-numeric strings) and finite (rejects `NaN`, `Infinity`, `-Infinity`).
- `latitude` must be within `[-90, 90]`; `longitude` must be within `[-180, 180]`.

### Error Response Envelope
Both endpoints return a consistent safe JSON structure without exposing raw provider error bodies, exception text, credentials, or internal server details:

```json
{
  "status": "error",
  "error": {
    "code": "INVALID_COORDINATES",
    "message": "Invalid latitude or longitude query parameters.",
    "details": {
      "latitude": "latitude query parameter is required."
    }
  }
}
```

| Condition | Error Code | HTTP Status |
|---|---|---|
| Missing/invalid coordinates or `*InputError` | `INVALID_COORDINATES` | `400 Bad Request` |
| Upstream request timeout (`*TimeoutError`) | `PROVIDER_TIMEOUT` | `504 Gateway Timeout` |
| Invalid JSON/UTF-8 or missing expected fields (`*InvalidResponseError`) | `PROVIDER_INVALID_RESPONSE` | `502 Bad Gateway` |
| Upstream HTTP error, connection error, or API error flag (`*APIError`) | `PROVIDER_UNAVAILABLE` | `502 Bad Gateway` |

---

## 7. Files Created or Modified

- **Created (Backend):**
  - `backend/environment/__init__.py`
  - `backend/environment/apps.py`
  - `backend/environment/views.py`
  - `backend/environment/urls.py`
  - `backend/environment/services/__init__.py`
  - `backend/environment/services/open_meteo_weather.py`
  - `backend/environment/services/open_meteo_air_quality.py`
- **Modified (Backend):**
  - `backend/config/settings.py` (registered `'environment'` in `INSTALLED_APPS`)
  - `backend/config/urls.py` (mounted `environment.urls` under `/api/v1/environment/`)
- **Created / Modified (Frontend):**
  - `frontend/src/services/environmentService.js` *(created)*
  - `frontend/src/services/api.js` *(updated `ApiError` and error-envelope parsing)*
- **Created / Updated (Documentation):**
  - `docs/module-reports/phase-02-data-collection.md` *(created)*
  - `README.md` *(updated project structure and local API endpoints table)*

No new Python or Node.js dependencies were installed, and no database models or migrations were created.

---

## 8. Actual Implementation Status and Limitations

### Testing and Verification Status
- **Not yet completed:** Automated unit/integration tests, Django system checks, frontend build checks, and live manual verification of `/api/v1/environment/weather/` and `/api/v1/environment/air-quality/` (against Open-Meteo and from the browser) have **not** been executed or recorded.

### What Is Implemented
- Open-Meteo Weather and Air Quality backend services using Python stdlib `urllib`.
- Public DRF endpoints `/api/v1/environment/weather/` and `/api/v1/environment/air-quality/` with consistent success/error JSON structures and safe error handling.
- Reusable frontend service functions (`fetchCurrentWeather`, `fetchCurrentAirQuality`) with coordinate validation and structured error parsing.

### What Is Not Yet Implemented
- **No PostgreSQL storage of environmental data:** Responses are returned directly from Open-Meteo requests and are **not** persisted to PostgreSQL (deferred to Phase 04).
- **No automated validation/quality scoring engine:** `Green`/`Yellow`/`Red` record quality classification is deferred to Phase 03.
- **No dashboard UI, charts, or interactive map:** Weather/air-quality readings are not displayed in the UI yet (Phases 05–06).
- **No location search, geocoding, or browser location detection.**
- **No caching, rate-limiting, or background ingestion scheduler.**
- **No citizen observations, admin moderation, plain-language explanations, recommendations, campaigns, or chatbot.**
- **Branch naming note:** Active Git branch is `phase02`, while `phases.md` lists `phase-02-data-collection`.

---

## 9. Completion Summary for Project Guide Submission

Phase 02 implements the end-to-end data collection code path from **Open-Meteo Weather & Air Quality APIs → Django backend services → standardized DRF `/api/v1/environment/` endpoints → reusable frontend service functions**, preserving source attribution, modeled-data origin labels, units, UTC timestamps, and `null` handling for missing readings with zero additional dependencies.

Automated tests and manual live verification against Open-Meteo have not been completed yet and should be performed before merging `phase02` into `develop` and proceeding to Phase 03 (Data Validation) and Phase 04 (Database Storage).
