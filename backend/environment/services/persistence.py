"""Transactional persistence service for validated environmental readings.

Saves normalized Phase 02–03 weather and air-quality records into
`EnvironmentalReading` without altering existing API contracts, models,
or validation rules.

Key guarantees:
- Requires an existing persisted `Location`; never auto-creates locations.
- Maps readings to existing seeded `EnvironmentalParameter` and `DataSource`
  records (`open-meteo-weather` / `open-meteo-air-quality`).
- Preserves missing/unavailable values as `NULL`; never fabricates readings.
- Stores `red`-quality records for auditability rather than discarding them.
- Uses `transaction.atomic()` and `update_or_create()` keyed on the model's
  unique constraint `(location, parameter, data_source, recorded_at)`.
- Keeps data freshness dynamically calculable from `recorded_at` and
  `fetched_at` (no stored stale-status flag).
"""

from datetime import datetime, timezone
import math
from typing import Any

from django.db import transaction

from environment.air_quality_validator import validate_air_quality_data
from environment.models import DataSource, EnvironmentalParameter, EnvironmentalReading
from environment.quality_classifier import classify_issues
from environment.validation_rules import (
    CATEGORY_AIR_QUALITY,
    CATEGORY_WEATHER,
    VARIABLE_RULES_BY_CATEGORY,
    normalize_unit,
    parse_iso_timestamp,
)
from environment.weather_validator import validate_weather_data
from locations.models import Location

DATA_SOURCE_SLUG_BY_CATEGORY: dict[str, str] = {
    CATEGORY_WEATHER: 'open-meteo-weather',
    CATEGORY_AIR_QUALITY: 'open-meteo-air-quality',
}

_VALIDATOR_BY_CATEGORY = {
    CATEGORY_WEATHER: validate_weather_data,
    CATEGORY_AIR_QUALITY: validate_air_quality_data,
}

_VALID_DATA_ORIGINS = frozenset(EnvironmentalReading.DataOrigin.values)


class PersistenceError(Exception):
    """Base error raised when persisting environmental readings fails."""


class PersistenceInputError(PersistenceError):
    """Raised when the location, record payload, or metadata is invalid for storage."""


class PersistenceConfigurationError(PersistenceError):
    """Raised when required seeded DataSource or EnvironmentalParameter rows are missing."""


def _validate_location(location: Any) -> Location:
    if not isinstance(location, Location) or location.pk is None:
        raise PersistenceInputError(
            'A saved Location instance is required; locations are not auto-created.'
        )
    return location


def _resolve_category(record: dict[str, Any], explicit_category: str | None) -> str:
    record_category = record.get('category')

    if explicit_category is not None:
        if explicit_category not in DATA_SOURCE_SLUG_BY_CATEGORY:
            raise PersistenceInputError(f'Unsupported category: {explicit_category!r}.')
        if 'category' in record and record_category != explicit_category:
            raise PersistenceInputError(
                f'Record category {record_category!r} does not match expected '
                f'category {explicit_category!r}.'
            )
        return explicit_category

    if isinstance(record_category, str) and record_category in DATA_SOURCE_SLUG_BY_CATEGORY:
        return record_category

    raise PersistenceInputError(
        'Record must include a supported "category" ("weather" or "air_quality").'
    )


def _parse_required_datetime(value: Any, field_name: str) -> datetime:
    parsed, is_aware = parse_iso_timestamp(value)
    if parsed is None:
        raise PersistenceInputError(
            f'Valid ISO 8601 timestamp "{field_name}" is required for persistence.'
        )
    if not is_aware:
        return parsed.replace(tzinfo=timezone.utc)
    return parsed


def _coerce_storable_value(raw_value: Any) -> float | None:
    """Return a finite float for storage, or None for null/non-numeric/non-finite values."""
    if raw_value is None or isinstance(raw_value, bool):
        return None
    if isinstance(raw_value, (int, float)) and math.isfinite(raw_value):
        return float(raw_value)
    return None


def _coerce_interval_seconds(raw_value: Any) -> int | None:
    if raw_value is None or isinstance(raw_value, bool):
        return None
    if isinstance(raw_value, int) and raw_value >= 0:
        return raw_value
    return None


def _split_issues_by_parameter(
    issues: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], dict[str, list[dict[str, Any]]]]:
    """Separate record-level issues from per-reading issues."""
    global_issues: list[dict[str, Any]] = []
    by_parameter: dict[str, list[dict[str, Any]]] = {}

    for issue in issues:
        if not isinstance(issue, dict):
            global_issues.append(issue)
            continue

        field = issue.get('field')
        if isinstance(field, str) and field.startswith('readings.'):
            parts = field.split('.')
            if len(parts) >= 2 and parts[1]:
                by_parameter.setdefault(parts[1], []).append(issue)
                continue

        global_issues.append(issue)

    return global_issues, by_parameter


def _resolve_unit_snapshot(
    raw_reading: Any,
    parameter: EnvironmentalParameter,
) -> str:
    if isinstance(raw_reading, dict):
        reported_unit = raw_reading.get('unit')
        if isinstance(reported_unit, str) and reported_unit.strip():
            normalized = normalize_unit(reported_unit)
            if len(normalized) <= 30:
                return normalized
    return parameter.unit


def _persist_readings(
    location: Location,
    record: Any,
    validation_result: dict[str, Any] | None,
    *,
    category: str | None,
    reference_time: datetime | None,
) -> dict[str, Any]:
    saved_location = _validate_location(location)

    if not isinstance(record, dict):
        raise PersistenceInputError('Environmental record must be a dictionary.')

    resolved_category = _resolve_category(record, category)

    data_origin = record.get('data_origin')
    if not isinstance(data_origin, str) or data_origin not in _VALID_DATA_ORIGINS:
        raise PersistenceInputError(
            f'Unsupported or missing data_origin: {data_origin!r}.'
        )

    raw_note = record.get('data_origin_note')
    data_origin_note = raw_note.strip()[:255] if isinstance(raw_note, str) else ''

    recorded_at = _parse_required_datetime(record.get('observed_at'), 'observed_at')
    fetched_at = _parse_required_datetime(record.get('fetched_at'), 'fetched_at')
    interval_seconds = _coerce_interval_seconds(record.get('interval_seconds'))

    raw_readings = record.get('readings')
    if not isinstance(raw_readings, dict):
        raise PersistenceInputError('Record field "readings" must be a dictionary.')

    if validation_result is None:
        validator = _VALIDATOR_BY_CATEGORY[resolved_category]
        resolved_validation = validator(record, reference_time=reference_time)
    else:
        if not isinstance(validation_result, dict) or not isinstance(
            validation_result.get('issues'), list
        ):
            raise PersistenceInputError(
                'Provided validation_result must be a dictionary containing an "issues" list.'
            )
        declared_category = validation_result.get('category')
        if declared_category is not None and declared_category != resolved_category:
            raise PersistenceInputError(
                f'validation_result category {declared_category!r} does not match '
                f'expected category {resolved_category!r}.'
            )
        resolved_validation = validation_result

    source_slug = DATA_SOURCE_SLUG_BY_CATEGORY[resolved_category]
    try:
        data_source = DataSource.objects.get(slug=source_slug)
    except DataSource.DoesNotExist as exc:
        raise PersistenceConfigurationError(
            f'Required DataSource "{source_slug}" was not found. Run seed_environment first.'
        ) from exc

    supported_codes = tuple(VARIABLE_RULES_BY_CATEGORY[resolved_category].keys())
    parameters_by_code = {
        param.code: param
        for param in EnvironmentalParameter.objects.filter(code__in=supported_codes)
    }
    missing_codes = [code for code in supported_codes if code not in parameters_by_code]
    if missing_codes:
        raise PersistenceConfigurationError(
            'Missing seeded EnvironmentalParameter record(s): '
            f"{', '.join(missing_codes)}. Run seed_environment first."
        )

    global_issues, parameter_issues = _split_issues_by_parameter(
        resolved_validation['issues']
    )
    skipped_unknown = [code for code in raw_readings if code not in parameters_by_code]

    created_count = 0
    updated_count = 0
    saved_readings: list[dict[str, Any]] = []

    with transaction.atomic():
        for code in supported_codes:
            parameter = parameters_by_code[code]
            raw_reading = raw_readings.get(code)
            raw_value = raw_reading.get('value') if isinstance(raw_reading, dict) else None
            storable_value = _coerce_storable_value(raw_value)
            unit_snapshot = _resolve_unit_snapshot(raw_reading, parameter)

            reading_notes = [*global_issues, *parameter_issues.get(code, [])]
            quality = classify_issues(reading_notes)

            instance, created = EnvironmentalReading.objects.update_or_create(
                location=saved_location,
                parameter=parameter,
                data_source=data_source,
                recorded_at=recorded_at,
                defaults={
                    'value': storable_value,
                    'unit': unit_snapshot,
                    'data_origin': data_origin,
                    'data_origin_note': data_origin_note,
                    'quality_status': quality['status'],
                    'quality_error_count': quality['error_count'],
                    'quality_warning_count': quality['warning_count'],
                    'validation_notes': reading_notes,
                    'fetched_at': fetched_at,
                    'interval_seconds': interval_seconds,
                },
            )

            if created:
                created_count += 1
            else:
                updated_count += 1

            saved_readings.append(
                {
                    'id': instance.pk,
                    'parameter': code,
                    'value': instance.value,
                    'unit': instance.unit,
                    'quality_status': instance.quality_status,
                    'created': created,
                }
            )

    return {
        'location_id': saved_location.pk,
        'category': resolved_category,
        'data_source': data_source.slug,
        'recorded_at': recorded_at.isoformat(),
        'fetched_at': fetched_at.isoformat(),
        'created_count': created_count,
        'updated_count': updated_count,
        'skipped_unknown_parameters': skipped_unknown,
        'readings': saved_readings,
    }


def persist_environmental_readings(
    location: Location,
    record: dict[str, Any],
    validation_result: dict[str, Any] | None = None,
    *,
    reference_time: datetime | None = None,
) -> dict[str, Any]:
    """Persist validated weather or air-quality readings for an existing Location."""
    return _persist_readings(
        location,
        record,
        validation_result,
        category=None,
        reference_time=reference_time,
    )


def persist_weather_readings(
    location: Location,
    record: dict[str, Any],
    validation_result: dict[str, Any] | None = None,
    *,
    reference_time: datetime | None = None,
) -> dict[str, Any]:
    """Persist weather readings from either a raw service dict or API payload."""
    return _persist_readings(
        location,
        record,
        validation_result,
        category=CATEGORY_WEATHER,
        reference_time=reference_time,
    )


def persist_air_quality_readings(
    location: Location,
    record: dict[str, Any],
    validation_result: dict[str, Any] | None = None,
    *,
    reference_time: datetime | None = None,
) -> dict[str, Any]:
    """Persist air-quality readings from either a raw service dict or API payload."""
    return _persist_readings(
        location,
        record,
        validation_result,
        category=CATEGORY_AIR_QUALITY,
        reference_time=reference_time,
    )
