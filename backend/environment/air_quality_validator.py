"""Validator for normalized air-quality data records.

Wraps the shared validation rules in `validation_rules.py` so callers can
validate either standardized `/api/v1/environment/air-quality/` payloads or raw
normalized dicts returned by `fetch_current_air_quality()`.

Note: Validation evaluates **data quality** only (structure, types, units,
timestamps, freshness, and physical plausibility). High pollutant levels that
fall within physically plausible bounds remain valid (`green` quality status)
and are never penalized because environmental conditions are poor.
"""

from datetime import datetime
from typing import Any

from .validation_rules import (
    CATEGORY_AIR_QUALITY,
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


def validate_air_quality_data(
    record: Any,
    *,
    reference_time: datetime | None = None,
) -> dict[str, Any]:
    """Validate an air-quality data record without modifying the original input.

    Supports both:
    - Full API payloads containing `"category": "air_quality"`.
    - Direct `fetch_current_air_quality()` payloads that omit `"category"`
      (applied on a shallow copy so the caller's record is never mutated).

    Args:
        record: Air-quality record dictionary (malformed values are handled safely).
        reference_time: Optional UTC datetime for deterministic freshness checks.

    Returns:
        Standardized validation result dict from `validate_environment_record()`.
    """
    if not isinstance(record, dict):
        return validate_environment_record(record, reference_time=reference_time)

    # Do not mutate the caller's dict when adapting or sanitizing `category`.
    if 'category' not in record:
        candidate = {**record, 'category': CATEGORY_AIR_QUALITY}
        return validate_environment_record(candidate, reference_time=reference_time)

    category = record.get('category')

    if not isinstance(category, str):
        candidate = {**record, 'category': None}
        return validate_environment_record(candidate, reference_time=reference_time)

    if category == CATEGORY_AIR_QUALITY:
        return validate_environment_record(record, reference_time=reference_time)

    # Reject another supported category (e.g. "weather") explicitly while
    # still returning the standardized validation result shape for air quality.
    if category in SUPPORTED_CATEGORIES:
        candidate = {**record, 'category': CATEGORY_AIR_QUALITY}
        result = validate_environment_record(candidate, reference_time=reference_time)
        result['category'] = category
        mismatch = ValidationIssue(
            code='CATEGORY_MISMATCH',
            severity=SEVERITY_ERROR,
            field='category',
            message=f'Expected category "{CATEGORY_AIR_QUALITY}", received "{category}".',
        )
        return _with_error_issue(result, mismatch)

    return validate_environment_record(record, reference_time=reference_time)
