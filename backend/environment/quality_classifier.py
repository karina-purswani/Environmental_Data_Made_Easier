"""Data-quality classification helpers for environmental validation results.

Concept separation (per Architecture.md and rules.md):
- **Data quality** (`green` / `yellow` / `red`) indicates whether a record
  passed the application's validation checks.
- **Environmental condition** describes the physical environment itself
  (for example, poor air quality or severe weather). A valid poor-condition
  reading is still classified as `green` (Usable).
- **Data origin** identifies where a record came from (official station,
  modeled/forecast data, public dataset, or citizen observation).
- **Freshness** describes when the observation was recorded and retrieved.

This module classifies **data quality only** using existing validation results
and issue severities from `validation_rules.py`.
"""

from typing import Any

from .validation_rules import (
    QUALITY_GREEN,
    QUALITY_RED,
    QUALITY_YELLOW,
    SEVERITY_ERROR,
    SEVERITY_WARNING,
    ValidationIssue,
    determine_quality_status,
)

QUALITY_METADATA: dict[str, dict[str, Any]] = {
    QUALITY_GREEN: {
        'label': 'Usable',
        'meaning': (
            'Record passed all implemented data-quality checks. '
            'This describes record quality only, not environmental condition.'
        ),
        'is_usable': True,
    },
    QUALITY_YELLOW: {
        'label': 'Needs attention',
        'meaning': (
            'Record has warnings (such as incomplete optional readings, missing '
            'attribution, or aged/uncertain timestamps) but no blocking errors. '
            'Use with appropriate context and attribution.'
        ),
        'is_usable': True,
    },
    QUALITY_RED: {
        'label': 'Not for use',
        'meaning': (
            'Record has one or more validation errors or could not be verified '
            'and should not be used in normal public summaries.'
        ),
        'is_usable': False,
    },
}


def get_quality_info(quality_status: str) -> dict[str, Any]:
    """Return status, human-readable label, meaning, and usability metadata.

    Raises:
        ValueError: If `quality_status` is not one of `green`, `yellow`, or `red`.
    """
    metadata = QUALITY_METADATA.get(quality_status)
    if metadata is None:
        raise ValueError(f'Unsupported quality status: {quality_status!r}.')

    return {
        'status': quality_status,
        'label': metadata['label'],
        'meaning': metadata['meaning'],
        'is_usable': metadata['is_usable'],
    }


def _extract_severity(issue: Any) -> str | None:
    if isinstance(issue, ValidationIssue):
        return issue.severity
    if isinstance(issue, dict):
        severity = issue.get('severity')
        if severity in (SEVERITY_ERROR, SEVERITY_WARNING):
            return severity
    return None


def classify_issues(issues: Any) -> dict[str, Any]:
    """Classify data quality from `ValidationIssue` objects or issue dicts.

    Reuses `determine_quality_status()` so precedence remains single-sourced:
    - Any error -> `red` (Not for use)
    - Warnings without errors -> `yellow` (Needs attention)
    - No issues -> `green` (Usable)
    - Malformed issue containers or unrecognized entries -> `red` (Not for use)
    """
    if not isinstance(issues, (list, tuple)):
        return {
            **get_quality_info(QUALITY_RED),
            'error_count': 1,
            'warning_count': 0,
        }

    normalized_issues: list[ValidationIssue] = []
    error_count = 0
    warning_count = 0

    for item in issues:
        severity = _extract_severity(item)
        if severity == SEVERITY_ERROR:
            error_count += 1
            normalized_issues.append(
                ValidationIssue(code='CLASSIFIED_ERROR', severity=SEVERITY_ERROR, field='', message='')
            )
        elif severity == SEVERITY_WARNING:
            warning_count += 1
            normalized_issues.append(
                ValidationIssue(code='CLASSIFIED_WARNING', severity=SEVERITY_WARNING, field='', message='')
            )
        else:
            error_count += 1
            normalized_issues.append(
                ValidationIssue(code='MALFORMED_ISSUE', severity=SEVERITY_ERROR, field='', message='')
            )

    status = determine_quality_status(normalized_issues)
    return {
        **get_quality_info(status),
        'error_count': error_count,
        'warning_count': warning_count,
    }


def classify_data_quality(validation_result: Any) -> dict[str, Any]:
    """Classify data quality from a standardized validator result dictionary.

    Accepts outputs from `validate_environment_record()`,
    `validate_weather_data()`, or `validate_air_quality_data()`. Does not
    mutate the input dictionary and does not conflate data quality with
    environmental condition, data origin, or freshness.

    Returns:
        Dictionary with `status`, `label`, `meaning`, `is_usable`,
        `error_count`, and `warning_count`.
    """
    if not isinstance(validation_result, dict) or 'issues' not in validation_result:
        return {
            **get_quality_info(QUALITY_RED),
            'error_count': 1,
            'warning_count': 0,
        }

    return classify_issues(validation_result.get('issues'))
