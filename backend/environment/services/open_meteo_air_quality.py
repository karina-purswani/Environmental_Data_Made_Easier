"""Client service for fetching current modeled air-quality data from Open-Meteo."""

from datetime import datetime, timezone
import json
import math
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from .open_meteo_weather import (
    DEFAULT_TIMEOUT_SECONDS,
    SOURCE_NAME,
    USER_AGENT,
    WeatherInputError,
    _normalize_timestamp,
    _validate_coordinate,
)

OPEN_METEO_AIR_QUALITY_URL = 'https://air-quality-api.open-meteo.com/v1/air-quality'

DATA_ORIGIN = 'modeled_data'
DATA_ORIGIN_DESCRIPTION = (
    'Modeled atmospheric composition data from Open-Meteo, '
    'not direct local monitoring-station measurements.'
)
SOURCE_ATTRIBUTION = 'Air quality data by Open-Meteo.com (CC BY 4.0)'

_FIELD_MAP = (
    ('pm2_5', 'pm2_5', 'µg/m³'),
    ('pm10', 'pm10', 'µg/m³'),
    ('carbon_monoxide', 'carbon_monoxide', 'µg/m³'),
    ('nitrogen_dioxide', 'nitrogen_dioxide', 'µg/m³'),
    ('sulphur_dioxide', 'sulphur_dioxide', 'µg/m³'),
    ('ozone', 'ozone', 'µg/m³'),
)
_CURRENT_VARIABLES = ','.join(api_key for _, api_key, _ in _FIELD_MAP)


class AirQualityServiceError(Exception):
    """Base error raised when fetching or parsing air-quality data fails."""

    def __init__(self, message: str, *, status_code: int | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class AirQualityInputError(AirQualityServiceError):
    """Raised when latitude, longitude, or request options are invalid."""


class AirQualityTimeoutError(AirQualityServiceError):
    """Raised when the Open-Meteo Air Quality API request times out."""


class AirQualityAPIError(AirQualityServiceError):
    """Raised when Open-Meteo returns an HTTP error or cannot be reached."""


class AirQualityInvalidResponseError(AirQualityServiceError):
    """Raised when Open-Meteo returns invalid JSON or an unexpected structure."""


def _validate_coordinates(latitude: float, longitude: float) -> tuple[float, float]:
    try:
        lat = _validate_coordinate(latitude, 'latitude', -90.0, 90.0)
        lon = _validate_coordinate(longitude, 'longitude', -180.0, 180.0)
    except WeatherInputError as exc:
        raise AirQualityInputError(exc.message) from exc
    return lat, lon


def _build_request_url(latitude: float, longitude: float) -> str:
    query = urlencode(
        {
            'latitude': latitude,
            'longitude': longitude,
            'current': _CURRENT_VARIABLES,
            'timezone': 'UTC',
        }
    )
    return f'{OPEN_METEO_AIR_QUALITY_URL}?{query}'


def _parse_response_payload(raw_bytes: bytes) -> dict[str, Any]:
    try:
        payload = json.loads(raw_bytes.decode('utf-8'))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise AirQualityInvalidResponseError(
            'Open-Meteo Air Quality API returned an invalid JSON response.'
        ) from exc

    if not isinstance(payload, dict):
        raise AirQualityInvalidResponseError(
            'Open-Meteo Air Quality API returned an unexpected response format.'
        )

    if payload.get('error') is True:
        raise AirQualityAPIError(
            'Open-Meteo Air Quality API reported an error for this request.'
        )

    return payload


def _normalize_air_quality_payload(
    payload: dict[str, Any],
    requested_latitude: float,
    requested_longitude: float,
    fetched_at: str,
) -> dict[str, Any]:
    current = payload.get('current')
    current_units = payload.get('current_units')

    if not isinstance(current, dict) or not isinstance(current_units, dict):
        raise AirQualityInvalidResponseError(
            'Open-Meteo Air Quality API response is missing current data or units.'
        )

    raw_time = current.get('time')
    if not isinstance(raw_time, str) or not raw_time.strip():
        raise AirQualityInvalidResponseError(
            'Open-Meteo Air Quality API response is missing the observation timestamp.'
        )

    observed_at = _normalize_timestamp(
        raw_time.strip(),
        payload.get('utc_offset_seconds'),
    )

    readings: dict[str, dict[str, Any]] = {}
    for output_key, api_key, default_unit in _FIELD_MAP:
        reported_unit = current_units.get(api_key)
        readings[output_key] = {
            'value': current.get(api_key),
            'unit': reported_unit if isinstance(reported_unit, str) and reported_unit else default_unit,
        }

    return {
        'source': SOURCE_NAME,
        'data_origin': DATA_ORIGIN,
        'data_origin_note': DATA_ORIGIN_DESCRIPTION,
        'attribution': SOURCE_ATTRIBUTION,
        'location': {
            'latitude': payload.get('latitude', requested_latitude),
            'longitude': payload.get('longitude', requested_longitude),
            'requested_latitude': requested_latitude,
            'requested_longitude': requested_longitude,
            'elevation': payload.get('elevation'),
        },
        'observed_at': observed_at,
        'fetched_at': fetched_at,
        'timezone': payload.get('timezone', 'UTC'),
        'interval_seconds': current.get('interval'),
        'readings': readings,
    }


def fetch_current_air_quality(
    latitude: float,
    longitude: float,
    *,
    timeout: float = DEFAULT_TIMEOUT_SECONDS,
) -> dict[str, Any]:
    """Fetch current modeled air-quality data from Open-Meteo.

    Note: Open-Meteo `/v1/air-quality` provides modeled values rather than
    direct local monitoring-station measurements.

    Args:
        latitude: Geographic latitude in decimal degrees (-90 to 90).
        longitude: Geographic longitude in decimal degrees (-180 to 180).
        timeout: Request timeout in seconds (must be positive).

    Returns:
        Normalized dictionary with observation timestamp, fetch timestamp,
        source/origin metadata, attribution, location coordinates, and
        pollutant readings with units.

    Raises:
        AirQualityInputError: If coordinates or timeout are invalid.
        AirQualityTimeoutError: If the upstream request times out.
        AirQualityAPIError: If the upstream API returns an HTTP error or is unreachable.
        AirQualityInvalidResponseError: If JSON decoding or payload validation fails.
    """
    lat, lon = _validate_coordinates(latitude, longitude)

    if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or not math.isfinite(timeout) or timeout <= 0:
        raise AirQualityInputError('timeout must be a positive finite number.')

    url = _build_request_url(lat, lon)
    request = Request(
        url,
        headers={
            'Accept': 'application/json',
            'User-Agent': USER_AGENT,
        },
        method='GET',
    )

    try:
        with urlopen(request, timeout=timeout) as response:
            raw_bytes = response.read()
    except HTTPError as exc:
        raise AirQualityAPIError(
            f'Open-Meteo Air Quality API returned HTTP {exc.code}.',
            status_code=exc.code,
        ) from exc
    except TimeoutError as exc:
        raise AirQualityTimeoutError(
            'Open-Meteo Air Quality API request timed out.'
        ) from exc
    except URLError as exc:
        if isinstance(exc.reason, TimeoutError):
            raise AirQualityTimeoutError(
                'Open-Meteo Air Quality API request timed out.'
            ) from exc
        raise AirQualityAPIError(
            'Unable to reach the Open-Meteo Air Quality API.'
        ) from exc

    fetched_at = datetime.now(timezone.utc).isoformat()
    payload = _parse_response_payload(raw_bytes)
    return _normalize_air_quality_payload(payload, lat, lon, fetched_at)
