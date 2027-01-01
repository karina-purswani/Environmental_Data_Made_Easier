"""Reusable validation rules for weather and air-quality records.

Important distinction:
- Validation checks **data quality** (structure, completeness, type, unit,
  timestamp validity, freshness, and physical plausibility).
- It does **not** judge **environmental condition**. Valid records representing
  poor air quality or severe weather remain valid (`green` quality status).
- Missing optional readings are reported with status `'missing'` (`warning`),
  kept distinct from malformed or implausible `'invalid'` readings (`error`).
"""

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import math
from typing import Any

QUALITY_GREEN = 'green'
QUALITY_YELLOW = 'yellow'
QUALITY_RED = 'red'

SEVERITY_WARNING = 'warning'
SEVERITY_ERROR = 'error'

READING_VALID = 'valid'
READING_MISSING = 'missing'
READING_INVALID = 'invalid'

FRESHNESS_FRESH = 'fresh'
FRESHNESS_STALE = 'stale'
FRESHNESS_FUTURE = 'future'
FRESHNESS_UNKNOWN = 'unknown'

CATEGORY_WEATHER = 'weather'
CATEGORY_AIR_QUALITY = 'air_quality'
SUPPORTED_CATEGORIES = (CATEGORY_WEATHER, CATEGORY_AIR_QUALITY)

REQUIRED_METADATA_FIELDS = (
    'source',
    'category',
    'data_origin',
    'location',
    'observed_at',
    'fetched_at',
)

SUPPORTED_WMO_WEATHER_CODES: frozenset[int] = frozenset(
    {
        0, 1, 2, 3,
        45, 48,
        51, 53, 55, 56, 57,
        61, 63, 65, 66, 67,
        71, 73, 75, 77,
        80, 81, 82, 85, 86,
        95, 96, 99,
    }
)

MAX_FUTURE_SKEW = timedelta(minutes=15)

FRESHNESS_THRESHOLDS: dict[str, timedelta] = {
    CATEGORY_WEATHER: timedelta(hours=3),
    CATEGORY_AIR_QUALITY: timedelta(hours=6),
}

# Normalize micro sign variants (U+03BC Greek mu vs U+00B5 micro sign).
_UNIT_CHAR_TRANSLATION = str.maketrans({'μ': 'µ'})


@dataclass(frozen=True)
class VariableRule:
    """Physical plausibility and structural rule for a single parameter."""

    name: str
    category: str
    allowed_units: tuple[str, ...]
    min_value: float
    max_value: float
    integer_only: bool = False
    required: bool = False
    allowed_values: frozenset[int | float] | None = None
    description: str = ''


@dataclass(frozen=True)
class ValidationIssue:
    """Structured issue emitted by validation rules."""

    code: str
    severity: str
    field: str
    message: str

    def to_dict(self) -> dict[str, str]:
        return {
            'code': self.code,
            'severity': self.severity,
            'field': self.field,
            'message': self.message,
        }


# Ranges reflect broad physical plausibility, NOT environmental health limits.
WEATHER_VARIABLE_RULES: dict[str, VariableRule] = {
    'temperature': VariableRule(
        name='temperature',
        category=CATEGORY_WEATHER,
        allowed_units=('°C',),
        min_value=-90.0,
        max_value=60.0,
        description='Ambient air temperature at 2m height (°C).',
    ),
    'relative_humidity': VariableRule(
        name='relative_humidity',
        category=CATEGORY_WEATHER,
        allowed_units=('%',),
        min_value=0.0,
        max_value=100.0,
        description='Relative humidity percentage (0–100%).',
    ),
    'precipitation': VariableRule(
        name='precipitation',
        category=CATEGORY_WEATHER,
        allowed_units=('mm',),
        min_value=0.0,
        max_value=500.0,
        description='Precipitation depth in millimetres.',
    ),
    'wind_speed': VariableRule(
        name='wind_speed',
        category=CATEGORY_WEATHER,
        allowed_units=('km/h',),
        min_value=0.0,
        max_value=450.0,
        description='Wind speed at 10m height (km/h).',
    ),
    'weather_code': VariableRule(
        name='weather_code',
        category=CATEGORY_WEATHER,
        allowed_units=('wmo code',),
        min_value=0,
        max_value=99,
        integer_only=True,
        allowed_values=SUPPORTED_WMO_WEATHER_CODES,
        description='Supported WMO weather interpretation code.',
    ),
}

# Generous upper bounds allow extreme smog, wildfire, and dust-storm readings
# to remain valid data records when the environmental condition is severe.
AIR_QUALITY_VARIABLE_RULES: dict[str, VariableRule] = {
    'pm2_5': VariableRule(
        name='pm2_5',
        category=CATEGORY_AIR_QUALITY,
        allowed_units=('µg/m³',),
        min_value=0.0,
        max_value=2000.0,
        description='Fine particulate matter (PM2.5) concentration (µg/m³).',
    ),
    'pm10': VariableRule(
        name='pm10',
        category=CATEGORY_AIR_QUALITY,
        allowed_units=('µg/m³',),
        min_value=0.0,
        max_value=5000.0,
        description='Coarse particulate matter (PM10) concentration (µg/m³).',
    ),
    'carbon_monoxide': VariableRule(
        name='carbon_monoxide',
        category=CATEGORY_AIR_QUALITY,
        allowed_units=('µg/m³',),
        min_value=0.0,
        max_value=100000.0,
        description='Carbon monoxide (CO) concentration (µg/m³).',
    ),
    'nitrogen_dioxide': VariableRule(
        name='nitrogen_dioxide',
        category=CATEGORY_AIR_QUALITY,
        allowed_units=('µg/m³',),
        min_value=0.0,
        max_value=5000.0,
        description='Nitrogen dioxide (NO2) concentration (µg/m³).',
    ),
    'sulphur_dioxide': VariableRule(
        name='sulphur_dioxide',
        category=CATEGORY_AIR_QUALITY,
        allowed_units=('µg/m³',),
        min_value=0.0,
        max_value=5000.0,
        description='Sulphur dioxide (SO2) concentration (µg/m³).',
    ),
    'ozone': VariableRule(
        name='ozone',
        category=CATEGORY_AIR_QUALITY,
        allowed_units=('µg/m³',),
        min_value=0.0,
        max_value=2000.0,
        description='Ozone (O3) concentration (µg/m³).',
    ),
}

VARIABLE_RULES_BY_CATEGORY: dict[str, dict[str, VariableRule]] = {
    CATEGORY_WEATHER: WEATHER_VARIABLE_RULES,
    CATEGORY_AIR_QUALITY: AIR_QUALITY_VARIABLE_RULES,
}


def normalize_unit(unit: str) -> str:
    """Normalize unit text for consistent comparison."""
    return unit.strip().translate(_UNIT_CHAR_TRANSLATION)


def is_valid_number(value: Any, *, integer_only: bool = False) -> bool:
    """Return True if value is a finite real number (rejecting booleans/NaN/inf)."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    if not math.isfinite(value):
        return False
    if integer_only and isinstance(value, float) and not value.is_integer():
        return False
    return True


def is_valid_unit(unit: Any, allowed_units: tuple[str, ...]) -> bool:
    """Return True if unit is a non-empty string matching allowed_units."""
    if not isinstance(unit, str) or not unit.strip():
        return False
    normalized = normalize_unit(unit)
    allowed_normalized = {normalize_unit(item) for item in allowed_units}
    return normalized in allowed_normalized


def parse_iso_timestamp(value: Any) -> tuple[datetime | None, bool]:
    """Parse an ISO 8601 timestamp string.

    Returns:
        Tuple of (parsed_datetime_or_none, is_timezone_aware).
    """
    if not isinstance(value, str) or not value.strip():
        return None, False

    raw = value.strip()
    if raw.endswith(('Z', 'z')):
        raw = raw[:-1] + '+00:00'

    try:
        parsed = datetime.fromisoformat(raw)
    except ValueError:
        return None, False

    return parsed, parsed.tzinfo is not None and parsed.utcoffset() is not None


def _is_non_empty_string(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def validate_metadata(record: dict[str, Any]) -> list[ValidationIssue]:
    """Validate required top-level metadata fields and location coordinates."""
    issues: list[ValidationIssue] = []

    if not isinstance(record, dict):
        return [
            ValidationIssue(
                code='INVALID_RECORD_TYPE',
                severity=SEVERITY_ERROR,
                field='record',
                message='Environmental record must be a dictionary.',
            )
        ]

    for field in ('source', 'data_origin'):
        if not _is_non_empty_string(record.get(field)):
            issues.append(
                ValidationIssue(
                    code='MISSING_METADATA',
                    severity=SEVERITY_ERROR,
                    field=field,
                    message=f'Required metadata field "{field}" is missing or empty.',
                )
            )

    category = record.get('category')
    if not _is_non_empty_string(category):
        issues.append(
            ValidationIssue(
                code='MISSING_METADATA',
                severity=SEVERITY_ERROR,
                field='category',
                message='Required metadata field "category" is missing or empty.',
            )
        )
    elif category not in SUPPORTED_CATEGORIES:
        issues.append(
            ValidationIssue(
                code='UNSUPPORTED_CATEGORY',
                severity=SEVERITY_ERROR,
                field='category',
                message=f'Category "{category}" is not supported.',
            )
        )

    location = record.get('location')
    if not isinstance(location, dict):
        issues.append(
            ValidationIssue(
                code='MISSING_LOCATION',
                severity=SEVERITY_ERROR,
                field='location',
                message='Required metadata field "location" must be an object with coordinates.',
            )
        )
    else:
        lat = location.get('latitude')
        lon = location.get('longitude')
        if not is_valid_number(lat) or lat < -90.0 or lat > 90.0:
            issues.append(
                ValidationIssue(
                    code='INVALID_COORDINATE',
                    severity=SEVERITY_ERROR,
                    field='location.latitude',
                    message='location.latitude must be a finite number between -90 and 90.',
                )
            )
        if not is_valid_number(lon) or lon < -180.0 or lon > 180.0:
            issues.append(
                ValidationIssue(
                    code='INVALID_COORDINATE',
                    severity=SEVERITY_ERROR,
                    field='location.longitude',
                    message='location.longitude must be a finite number between -180 and 180.',
                )
            )

    if not _is_non_empty_string(record.get('attribution')):
        issues.append(
            ValidationIssue(
                code='MISSING_ATTRIBUTION',
                severity=SEVERITY_WARNING,
                field='attribution',
                message='Metadata field "attribution" is missing or empty.',
            )
        )

    return issues


def validate_timestamps(
    record: dict[str, Any],
    *,
    reference_time: datetime | None = None,
    category: str | None = None,
) -> tuple[dict[str, Any], list[ValidationIssue]]:
    """Validate observation/fetch timestamps and assess observation freshness."""
    issues: list[ValidationIssue] = []
    now = reference_time if reference_time is not None else datetime.now(timezone.utc)
    if now.tzinfo is None or now.utcoffset() is None:
        now = now.replace(tzinfo=timezone.utc)

    parsed_fields: dict[str, datetime | None] = {
        'observed_at': None,
        'fetched_at': None,
    }

    for field in ('observed_at', 'fetched_at'):
        raw_value = record.get(field) if isinstance(record, dict) else None
        if raw_value is None or (isinstance(raw_value, str) and not raw_value.strip()):
            issues.append(
                ValidationIssue(
                    code='MISSING_TIMESTAMP',
                    severity=SEVERITY_ERROR,
                    field=field,
                    message=f'Required timestamp "{field}" is missing.',
                )
            )
            continue

        parsed, is_aware = parse_iso_timestamp(raw_value)
        if parsed is None:
            issues.append(
                ValidationIssue(
                    code='INVALID_TIMESTAMP',
                    severity=SEVERITY_ERROR,
                    field=field,
                    message=f'Timestamp "{field}" is not a valid ISO 8601 value.',
                )
            )
            continue

        if not is_aware:
            issues.append(
                ValidationIssue(
                    code='NAIVE_TIMESTAMP',
                    severity=SEVERITY_WARNING,
                    field=field,
                    message=f'Timestamp "{field}" is missing timezone information; UTC is assumed.',
                )
            )
            parsed = parsed.replace(tzinfo=timezone.utc)

        parsed_fields[field] = parsed

        if parsed - now > MAX_FUTURE_SKEW:
            issues.append(
                ValidationIssue(
                    code='FUTURE_TIMESTAMP',
                    severity=SEVERITY_ERROR,
                    field=field,
                    message=f'Timestamp "{field}" is unreasonably far in the future.',
                )
            )

    observed_dt = parsed_fields['observed_at']
    fetched_dt = parsed_fields['fetched_at']
    if observed_dt is not None and fetched_dt is not None:
        if observed_dt - fetched_dt > MAX_FUTURE_SKEW:
            issues.append(
                ValidationIssue(
                    code='TIMESTAMP_ORDER_INVALID',
                    severity=SEVERITY_WARNING,
                    field='observed_at',
                    message='Observation timestamp is ahead of fetch timestamp beyond allowed skew.',
                )
            )

    resolved_category = category if category is not None else (
        record.get('category') if isinstance(record, dict) else None
    )
    max_age = FRESHNESS_THRESHOLDS.get(resolved_category)

    freshness: dict[str, Any] = {
        'status': FRESHNESS_UNKNOWN,
        'age_seconds': None,
        'max_age_seconds': max_age.total_seconds() if max_age is not None else None,
    }

    if observed_dt is not None:
        age = now - observed_dt
        age_seconds = age.total_seconds()
        freshness['age_seconds'] = age_seconds

        if -age > MAX_FUTURE_SKEW:
            freshness['status'] = FRESHNESS_FUTURE
        elif max_age is not None and age > max_age:
            freshness['status'] = FRESHNESS_STALE
            issues.append(
                ValidationIssue(
                    code='STALE_DATA',
                    severity=SEVERITY_WARNING,
                    field='observed_at',
                    message='Observation timestamp exceeds the configured freshness threshold.',
                )
            )
        elif max_age is not None:
            freshness['status'] = FRESHNESS_FRESH

    timestamp_result = {
        'observed_at': record.get('observed_at') if isinstance(record, dict) else None,
        'fetched_at': record.get('fetched_at') if isinstance(record, dict) else None,
        'freshness': freshness,
    }
    return timestamp_result, issues


def validate_reading(
    variable: str,
    reading: Any,
    rule: VariableRule,
    *,
    is_present: bool = True,
) -> dict[str, Any]:
    """Validate a single reading entry against its VariableRule."""
    field = f'readings.{variable}'
    issues: list[ValidationIssue] = []

    if not is_present or reading is None:
        severity = SEVERITY_ERROR if rule.required else SEVERITY_WARNING
        issues.append(
            ValidationIssue(
                code='MISSING_READING',
                severity=severity,
                field=field,
                message=f'Reading "{variable}" is missing.',
            )
        )
        return {
            'variable': variable,
            'status': READING_MISSING,
            'value': None,
            'unit': None,
            'issues': issues,
        }

    if not isinstance(reading, dict):
        issues.append(
            ValidationIssue(
                code='INVALID_READING_STRUCTURE',
                severity=SEVERITY_ERROR,
                field=field,
                message=f'Reading "{variable}" must be an object containing "value" and "unit".',
            )
        )
        return {
            'variable': variable,
            'status': READING_INVALID,
            'value': None,
            'unit': None,
            'issues': issues,
        }

    has_value_key = 'value' in reading
    has_unit_key = 'unit' in reading
    value = reading.get('value')
    unit = reading.get('unit')

    if not has_value_key or not has_unit_key:
        issues.append(
            ValidationIssue(
                code='INVALID_READING_STRUCTURE',
                severity=SEVERITY_ERROR,
                field=field,
                message=f'Reading "{variable}" must include both "value" and "unit" keys.',
            )
        )
        return {
            'variable': variable,
            'status': READING_INVALID,
            'value': value,
            'unit': unit,
            'issues': issues,
        }

    # Missing/null optional values are distinct from invalid data.
    if value is None:
        severity = SEVERITY_ERROR if rule.required else SEVERITY_WARNING
        issues.append(
            ValidationIssue(
                code='NULL_READING_VALUE',
                severity=severity,
                field=f'{field}.value',
                message=f'Reading "{variable}" value is null/unavailable.',
            )
        )
        if not is_valid_unit(unit, rule.allowed_units):
            issues.append(
                ValidationIssue(
                    code='INVALID_UNIT',
                    severity=SEVERITY_ERROR,
                    field=f'{field}.unit',
                    message=(
                        f'Unit for "{variable}" must be one of: '
                        f'{", ".join(rule.allowed_units)}.'
                    ),
                )
            )
            return {
                'variable': variable,
                'status': READING_INVALID,
                'value': None,
                'unit': unit,
                'issues': issues,
            }
        return {
            'variable': variable,
            'status': READING_MISSING,
            'value': None,
            'unit': unit,
            'issues': issues,
        }

    if not is_valid_number(value, integer_only=rule.integer_only):
        expected = 'finite integer' if rule.integer_only else 'finite number'
        issues.append(
            ValidationIssue(
                code='INVALID_NUMERIC_VALUE',
                severity=SEVERITY_ERROR,
                field=f'{field}.value',
                message=f'Reading "{variable}" value must be a {expected} (booleans/NaN/infinity rejected).',
            )
        )
    elif value < rule.min_value or value > rule.max_value:
        issues.append(
            ValidationIssue(
                code='OUT_OF_RANGE',
                severity=SEVERITY_ERROR,
                field=f'{field}.value',
                message=(
                    f'Reading "{variable}" value {value} is outside the physically '
                    f'plausible range [{rule.min_value}, {rule.max_value}].'
                ),
            )
        )
    elif rule.allowed_values is not None:
        comparable_value = int(value) if rule.integer_only else value
        if comparable_value not in rule.allowed_values:
            issues.append(
                ValidationIssue(
                    code='UNSUPPORTED_VALUE',
                    severity=SEVERITY_ERROR,
                    field=f'{field}.value',
                    message=(
                        f'Reading "{variable}" value {comparable_value} is not a '
                        f'supported value for "{variable}".'
                    ),
                )
            )

    if not is_valid_unit(unit, rule.allowed_units):
        issues.append(
            ValidationIssue(
                code='INVALID_UNIT',
                severity=SEVERITY_ERROR,
                field=f'{field}.unit',
                message=(
                    f'Unit for "{variable}" must be one of: '
                    f'{", ".join(rule.allowed_units)}.'
                ),
            )
        )

    reading_status = READING_INVALID if issues else READING_VALID
    return {
        'variable': variable,
        'status': reading_status,
        'value': value,
        'unit': unit,
        'issues': issues,
    }


def determine_quality_status(issues: list[ValidationIssue]) -> str:
    """Assign green/yellow/red data-quality status from collected issues."""
    if any(issue.severity == SEVERITY_ERROR for issue in issues):
        return QUALITY_RED
    if any(issue.severity == SEVERITY_WARNING for issue in issues):
        return QUALITY_YELLOW
    return QUALITY_GREEN


def validate_environment_record(
    record: dict[str, Any],
    *,
    reference_time: datetime | None = None,
) -> dict[str, Any]:
    """Validate a normalized weather or air-quality record consistently.

    Note: `quality_status` reflects record quality only, not environmental
    goodness or badness.
    """
    issues: list[ValidationIssue] = []

    metadata_issues = validate_metadata(record)
    issues.extend(metadata_issues)

    category = record.get('category') if isinstance(record, dict) else None
    timestamp_info, timestamp_issues = validate_timestamps(
        record,
        reference_time=reference_time,
        category=category if isinstance(category, str) else None,
    )
    issues.extend(timestamp_issues)

    reading_results: dict[str, dict[str, Any]] = {}
    rules = VARIABLE_RULES_BY_CATEGORY.get(category) if isinstance(category, str) else None
    raw_readings = record.get('readings') if isinstance(record, dict) else None

    if not isinstance(raw_readings, dict):
        issues.append(
            ValidationIssue(
                code='INVALID_READINGS_CONTAINER',
                severity=SEVERITY_ERROR,
                field='readings',
                message='Record field "readings" must be an object.',
            )
        )
    elif rules is not None:
        for variable, rule in rules.items():
            result = validate_reading(
                variable,
                raw_readings.get(variable),
                rule,
                is_present=variable in raw_readings,
            )
            issues.extend(result['issues'])
            reading_results[variable] = {
                **result,
                'issues': [issue.to_dict() for issue in result['issues']],
            }

        for extra_variable in raw_readings:
            if extra_variable not in rules:
                issues.append(
                    ValidationIssue(
                        code='UNKNOWN_VARIABLE',
                        severity=SEVERITY_WARNING,
                        field=f'readings.{extra_variable}',
                        message=f'Unexpected reading variable "{extra_variable}" has no validation rule.',
                    )
                )

    quality_status = determine_quality_status(issues)
    error_count = sum(1 for issue in issues if issue.severity == SEVERITY_ERROR)
    warning_count = sum(1 for issue in issues if issue.severity == SEVERITY_WARNING)

    return {
        'category': category if isinstance(category, str) else None,
        'quality_status': quality_status,
        'is_usable': quality_status in (QUALITY_GREEN, QUALITY_YELLOW),
        'metadata_valid': not any(issue.severity == SEVERITY_ERROR for issue in metadata_issues),
        'timestamps': timestamp_info,
        'readings': reading_results,
        'summary': {
            'valid_count': sum(1 for r in reading_results.values() if r['status'] == READING_VALID),
            'missing_count': sum(1 for r in reading_results.values() if r['status'] == READING_MISSING),
            'invalid_count': sum(1 for r in reading_results.values() if r['status'] == READING_INVALID),
            'warning_count': warning_count,
            'error_count': error_count,
        },
        'issues': [issue.to_dict() for issue in issues],
    }
