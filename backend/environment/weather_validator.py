"""Validator for normalized weather data records.

Wraps the shared validation rules in `validation_rules.py` so callers can
validate either standardized `/api/v1/environment/weather/` payloads or raw
normalized dicts returned by `fetch_current_weather()`.

Note: Validation evaluates **data quality** only (structure, types, units,
timestamps, freshness, and physical plausibility), never whether the weather
condition itself is favourable or severe.
"""

from datetime import datetime
from typing import Any

from .validation_rules import (
    CATEGORY_WEATHER,
    QUALITY_RED,
    SEVERITY_ERROR,
    SUPPORTED_CATEGORIES,
    ValidationIssue,
    validate_environment_record,
)


def _with_error_issue(result: dict[str, Any], issue: ValidationIssue) -> dict[str, Any]:
    """Attach an error issue and recompute top-level failure flags."""
    issues = [issue.to_dict(), *result['issues']]
    summary = {
        **result['summary'],
        'error_count': result['summary']['error_count'] + 1,
    }
    return {
        **result,
        'quality_status': QUALITY_RED,
        'is_usable': False,
        'metadata_valid': False,
        'summary': summary,
        'issues': issues,
    }


def validate_weather_data(
    record: Any,
    *,
    reference_time: datetime | None = None,
) -> dict[str, Any]:
    """Validate a weather data record without modifying the original input.

    Supports both:
    - Full API payloads containing `"category": "weather"`.
    - Direct `fetch_current_weather()` payloads that omit `"category"`
      (applied on a shallow copy so the caller's record is never mutated).

    Args:
        record: Weather record dictionary (malformed values are handled safely).
        reference_time: Optional UTC datetime for deterministic freshness checks.

    Returns:
        Standardized validation result dict from `validate_environment_record()`.
    """
    if not isinstance(record, dict):
        return validate_environment_record(record, reference_time=reference_time)

    # Do not mutate the caller's dict when adapting or sanitizing `category`.
    if 'category' not in record:
        candidate = {**record, 'category': CATEGORY_WEATHER}
        return validate_environment_record(candidate, reference_time=reference_time)

    category = record.get('category')

    if not isinstance(category, str):
        candidate = {**record, 'category': None}
        return validate_environment_record(candidate, reference_time=reference_time)

    if category == CATEGORY_WEATHER:
        return validate_environment_record(record, reference_time=reference_time)

    # Reject another supported category (e.g. "air_quality") explicitly while
    # still returning the standardized validation result shape for weather.
    if category in SUPPORTED_CATEGORIES:
        candidate = {**record, 'category': CATEGORY_WEATHER}
        result = validate_environment_record(candidate, reference_time=reference_time)
        result['category'] = category
        mismatch = ValidationIssue(
            code='CATEGORY_MISMATCH',
            severity=SEVERITY_ERROR,
            field='category',
            message=f'Expected category "{CATEGORY_WEATHER}", received "{category}".',
        )
        return _with_error_issue(result, mismatch)

    return validate_environment_record(record, reference_time=reference_time)
