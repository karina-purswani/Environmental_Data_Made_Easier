# Phase 03 — Data Validation and Quality Checking

**Branch:** `phase03` (note: `phases.md` lists `phase-03-data-validation`)  
**Status:** Implementation complete — pending automated testing and manual verification

---

## 1. Objective and Scope

Implement the Phase 03 data validation and quality-classification layer for weather and air-quality records, using Python standard library modules only, and integrate the resulting `data_quality` summary into the existing Django REST Framework endpoints:
- Reusable shared validation rules covering metadata, attribution, units, numeric safety, physical plausibility ranges, supported WMO weather codes, timestamps, and freshness.
- Dedicated non-mutating validators for weather and air-quality records.
- Reusable `green` / `yellow` / `red` data-quality classifier producing human-readable labels aligned with `design.md`.
- Integration into `GET /api/v1/environment/weather/` and `GET /api/v1/environment/air-quality/`.

**Out of scope for Phase 03:** PostgreSQL persistence of environmental readings/validation results (Phase 04), dashboard UI and `Chart.js` charts (Phase 05), `Leaflet` map (Phase 06), citizen observation submission/validation (Phase 07), admin moderation (Phase 08), plain-language environmental explanations and tips (Phase 09), and campaigns/chatbot (Phase 10).

---

## 2. Core Concept Separation

Per `PRD.md`, `Architecture.md`, and `rules.md`, this module strictly separates four concepts:
1. **Environmental condition:** What the reading describes about the physical environment (e.g., poor air quality or severe weather). Valid poor-condition readings are **never** penalized as invalid data.
2. **Data quality (`green` / `yellow` / `red`):** Whether the record passed the implemented structural, metadata, type, unit, timestamp, freshness, and physical plausibility checks.
3. **Data origin:** Whether the reading comes from modeled/forecast data, an official station, a public dataset, or a citizen observation (preserved from Phase 02).
4. **Freshness:** Observation age relative to the evaluation time (`fresh`, `stale`, `future`, or `unknown`), kept separate from `fetched_at` and never described as "live".

---

## 3. Validation Rules and Supported Ranges (`validation_rules.py`)

Implemented at `backend/environment/validation_rules.py` using Python standard library modules (`dataclasses`, `datetime`, `math`, `typing`).

### Metadata, Attribution, and Location Checks (`validate_metadata`)
- Record must be a `dict`.
- Required non-empty string fields: `source`, `data_origin`, and `category` (must be `"weather"` or `"air_quality"`). Missing/invalid values emit `error` issues (`INVALID_RECORD_TYPE`, `MISSING_METADATA`, `UNSUPPORTED_CATEGORY`).
- `location` must be a `dict` with finite numeric `latitude` (`[-90, 90]`) and `longitude` (`[-180, 180]`), rejecting booleans, `NaN`, and infinity (`MISSING_LOCATION`, `INVALID_COORDINATE` — `error`).
- `attribution` must be a non-empty string. Missing or empty `attribution` emits **`MISSING_ATTRIBUTION` (`warning`)**, producing `yellow` data quality while keeping `metadata_valid: True` and `is_usable: True` so it remains distinct from invalid records.

### Numeric and Unit Checks (`is_valid_number`, `is_valid_unit`)
- Rejects booleans (`True`/`False`), non-numeric types, `NaN`, `Infinity`, and `-Infinity`.
- Supports `integer_only=True` (accepts `int` or whole-number `float`, rejects fractional floats).
- Normalizes micro-sign variants (`μ` U+03BC and `µ` U+00B5) and trims whitespace when matching units against each variable's `allowed_units`.

### Supported Variable Ranges (Physical Plausibility — NOT Health Thresholds)

| Category | Variable | Allowed Unit | Valid Range | Notes |
|---|---|---|---|---|
| `weather` | `temperature` | `°C` | `-90.0` to `60.0` | Broad global ambient temperature bounds |
| `weather` | `relative_humidity` | `%` | `0.0` to `100.0` | Physical percentage bounds |
| `weather` | `precipitation` | `mm` | `0.0` to `500.0` | Rejects negative depth; allows extreme rain |
| `weather` | `wind_speed` | `km/h` | `0.0` to `450.0` | Rejects negative speed; allows extreme gusts |
| `weather` | `weather_code` | `wmo code` | Allowlist (`0`–`99`) | Integer-only WMO code allowlist (see below) |
| `air_quality` | `pm2_5` | `µg/m³` | `0.0` to `2000.0` | Generous bound for severe smog/wildfire events |
| `air_quality` | `pm10` | `µg/m³` | `0.0` to `5000.0` | Generous bound for severe dust storms |
| `air_quality` | `carbon_monoxide` | `µg/m³` | `0.0` to `100000.0` | Generous urban/fire spike bound |
| `air_quality` | `nitrogen_dioxide` | `µg/m³` | `0.0` to `5000.0` | Broad physical bound |
| `air_quality` | `sulphur_dioxide` | `µg/m³` | `0.0` to `5000.0` | Broad physical bound |
| `air_quality` | `ozone` | `µg/m³` | `0.0` to `2000.0` | Broad physical bound |

### WMO Weather-Code Validation (`SUPPORTED_WMO_WEATHER_CODES`)
`weather_code` uses `integer_only=True` and an explicit allowlist of 28 supported WMO weather interpretation codes:

```text
0, 1, 2, 3,
45, 48,
51, 53, 55, 56, 57,
61, 63, 65, 66, 67,
71, 73, 75, 77,
80, 81, 82, 85, 86,
95, 96, 99
```

Values outside `[0, 99]` emit `OUT_OF_RANGE` (`error`); integer codes within `0`–`99` that are not in the allowlist emit `UNSUPPORTED_VALUE` (`error`); non-integer or non-numeric values emit `INVALID_NUMERIC_VALUE` (`error`).

### Missing vs. Invalid Readings (`validate_reading`)
Each reading is classified into one of three distinct statuses without modifying or fabricating values:
- **`valid`:** Object with both `value` and `unit`, finite number within plausible bounds (and in `allowed_values` when configured), and matching unit.
- **`missing`:** Reading key omitted, reading is `None`, or `value` is `None` (with valid unit) on optional readings → emits `MISSING_READING` or `NULL_READING_VALUE` with **`warning`** severity (`yellow`), clearly distinguishable from invalid data.
- **`invalid`:** Non-dict reading, missing `value` or `unit` key, boolean/non-numeric/`NaN`/`inf` value, fractional `weather_code`, out-of-range value, unsupported WMO code, or invalid/missing unit → emits **`error`** severity (`red`).

Unexpected extra reading variables not present in the category's rule map emit `UNKNOWN_VARIABLE` (`warning`).

### Timestamp Validity and Freshness Thresholds (`validate_timestamps`)
- Both `observed_at` and `fetched_at` are required ISO 8601 strings (supporting trailing `Z`).
- Missing or unparseable timestamps emit `MISSING_TIMESTAMP` / `INVALID_TIMESTAMP` (`error`).
- Timezone-naive timestamps emit `NAIVE_TIMESTAMP` (`warning`, assuming UTC for comparison).
- Timestamps more than **`MAX_FUTURE_SKEW` (`15 minutes`)** ahead of `reference_time` emit `FUTURE_TIMESTAMP` (`error`).
- `observed_at` ahead of `fetched_at` beyond `15 minutes` emits `TIMESTAMP_ORDER_INVALID` (`warning`).
- Freshness compares `observed_at` against an injectable UTC `reference_time` (defaults to current UTC time):
  - **`weather`:** `3 hours` (`10800` s) — older emits `STALE_DATA` (`warning`, `freshness.status = "stale"`).
  - **`air_quality`:** `6 hours` (`21600` s) — older emits `STALE_DATA` (`warning`, `freshness.status = "stale"`).
  - Within threshold: `freshness.status = "fresh"`; unreasonably future: `"future"`; unparseable/missing: `"unknown"`.

---

## 4. Weather and Air-Quality Validators

- **`backend/environment/weather_validator.py` — `validate_weather_data(record, *, reference_time=None)`**
  - Validates `temperature`, `relative_humidity`, `precipitation`, `wind_speed`, and `weather_code` via `validate_environment_record()`.
- **`backend/environment/air_quality_validator.py` — `validate_air_quality_data(record, *, reference_time=None)`**
  - Validates `pm2_5`, `pm10`, `carbon_monoxide`, `nitrogen_dioxide`, `sulphur_dioxide`, and `ozone` via `validate_environment_record()`.

Both validators share the same behavior:
- Accept either full API payloads containing `"category"` or direct Open-Meteo service outputs omitting `"category"`.
- Never mutate the caller's original `record` (apply default `"category"` or sanitize non-string/unhashable `"category"` values on a shallow copy only).
- Handle non-`dict` inputs safely without raising unhandled exceptions (`quality_status: "red"`, `is_usable: False`).
- Flag cross-category mismatches (e.g., passing `"air_quality"` to `validate_weather_data` or `"weather"` to `validate_air_quality_data`) with a `CATEGORY_MISMATCH` error (`red`, `metadata_valid: False`, `is_usable: False`).
- Return the exact standardized result dict containing `category`, `quality_status`, `is_usable`, `metadata_valid`, `timestamps`, `readings`, `summary`, and `issues`.

---

## 5. Green, Yellow, and Red Data-Quality Classification (`quality_classifier.py`)

Implemented at `backend/environment/quality_classifier.py`, reusing `determine_quality_status()` and constants from `validation_rules.py` without duplicating validation or precedence logic:

| Status | Label | `is_usable` | Rule / Meaning |
|---|---|---|---|
| `green` | `Usable` | `true` | No warnings or errors; passed all implemented checks. Does not indicate favourable environmental condition. |
| `yellow` | `Needs attention` | `true` | One or more `warning` issues and no `error` issues (e.g., missing optional reading, missing attribution, naive timestamp, or stale data). |
| `red` | `Not for use` | `false` | One or more `error` issues (or malformed validation result/issue entries); should not be used in normal public summaries. |

Reusable functions:
- `get_quality_info(quality_status)` — returns `{ status, label, meaning, is_usable }` (raises `ValueError` for unsupported values).
- `classify_issues(issues)` — accepts `ValidationIssue` instances or serialized issue dicts and delegates precedence to `determine_quality_status()`.
- `classify_data_quality(validation_result)` — returns `{ status, label, meaning, is_usable, error_count, warning_count }` without mutating inputs.

---

## 6. Integration with Django API Endpoints

Updated `backend/environment/views.py` so `_build_success_response()` runs the matching validator (`validate_weather_data` for `CurrentWeatherView`, `validate_air_quality_data` for `CurrentAirQualityView`), classifies the result with `classify_data_quality()`, and attaches `data_quality` to HTTP `200` responses:

```json
{
  "status": "ok",
  "category": "weather",
  "source": "open-meteo",
  "data_origin": "modeled_forecast",
  "data_origin_note": "Modeled/forecast weather data from Open-Meteo, not direct local physical station measurements.",
  "attribution": "Weather data by Open-Meteo.com (CC BY 4.0)",
  "location": {},
  "observed_at": "2026-12-29T10:30:00+00:00",
  "fetched_at": "2026-12-29T10:35:00.000000+00:00",
  "timezone": "GMT",
  "interval_seconds": 900,
  "readings": {},
  "data_quality": {
    "status": "green",
    "label": "Usable",
    "meaning": "Record passed all implemented data-quality checks. This describes record quality only, not environmental condition.",
    "is_usable": true,
    "error_count": 0,
    "warning_count": 0
  }
}
```

- All existing readings, units, source, attribution, timestamps, data-origin metadata, and `null` handling are preserved unchanged.
- Existing coordinate validation (`INVALID_COORDINATES` / `400`), timeout (`PROVIDER_TIMEOUT` / `504`), invalid-response (`PROVIDER_INVALID_RESPONSE` / `502`), and provider-error (`PROVIDER_UNAVAILABLE` / `502`) handling remain unchanged.
- Internal exceptions, stack traces, and raw validation `issues` lists are **not** exposed in API responses.

---

## 7. Files Created and Modified

- **Created (Backend):**
  - `backend/environment/validation_rules.py`
  - `backend/environment/weather_validator.py`
  - `backend/environment/air_quality_validator.py`
  - `backend/environment/quality_classifier.py`
- **Modified (Backend):**
  - `backend/environment/views.py`
- **Created / Updated (Documentation):**
  - `docs/module-reports/phase-03-data-validation.md` *(created)*
  - `README.md` *(updated `backend/environment/` directory listing)*

No service modules (`open_meteo_weather.py`, `open_meteo_air_quality.py`), health-check endpoint, frontend files, database models, migrations, or dependencies were modified.

---

## 8. Actual Implementation Status and Limitations

### Testing and Verification Status
- **Not yet completed:** Automated unit/integration tests, Django system checks, and manual live verification of validation outcomes (`green`, `yellow`, `red`) through `/api/v1/environment/weather/` and `/api/v1/environment/air-quality/` have **not** been executed or recorded.

### What Is Implemented
- Shared validation rules (`validation_rules.py`) with physical plausibility ranges, supported WMO weather-code allowlist, metadata/attribution/unit/timestamp checks, freshness thresholds, and missing-vs-invalid reading distinction.
- Non-mutating weather and air-quality validators (`weather_validator.py`, `air_quality_validator.py`).
- Reusable `green` / `yellow` / `red` data-quality classifier (`quality_classifier.py`) with human-readable labels and meanings.
- Integration of `data_quality` into both `/api/v1/environment/` DRF endpoints without exposing internal details.

### What Is Not Yet Implemented
- **No PostgreSQL storage:** Neither environmental readings nor validation results are stored in PostgreSQL yet (deferred to Phase 04).
- **No frontend display of `data_quality`:** The React UI does not yet consume or render weather/air-quality readings or quality badges (deferred to Phase 05).
- **No dashboard, historical comparisons, charts (`Chart.js`), or map (`Leaflet`)** (Phases 05–06).
- **No citizen observation validation/submission, admin review workflows, plain-language explanations, tips, campaigns, or chatbot** (Phases 07–10).
- **Branch naming note:** Active Git branch is `phase03`, while `phases.md` lists `phase-03-data-validation`.

---

## 9. Completion Summary for Project Guide Submission

Phase 03 completes the data-validation and quality-classification layer on top of the Phase 02 Open-Meteo integrations, using Python standard library modules only. Both `/api/v1/environment/weather/` and `/api/v1/environment/air-quality/` now validate normalized records and return a consistent `data_quality` summary (`status`, `label`, `meaning`, `is_usable`, `error_count`, `warning_count`) while preserving clear separation between environmental condition, data quality, data origin, and freshness.

Automated tests and manual live verification have **not** been executed yet and should be completed before merging `phase03` into `develop` and proceeding to Phase 04 (Database and Storage).
