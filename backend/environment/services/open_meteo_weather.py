"""Client service for fetching current modeled weather data from Open-Meteo."""

from datetime import datetime, timezone
import json
import math
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

OPEN_METEO_WEATHER_URL = 'https://api.open-meteo.com/v1/forecast'
DEFAULT_TIMEOUT_SECONDS = 10.0
USER_AGENT = 'EnvironmentalAwarenessWebApp/0.1'

SOURCE_NAME = 'open-meteo'
DATA_ORIGIN = 'modeled_forecast'
SOURCE_ATTRIBUTION = 'Weather data by Open-Meteo.com (CC BY 4.0)'

_FIELD_MAP = (
    ('temperature', 'temperature_2m', '°C'),
    ('relative_humidity', 'relative_humidity_2m', '%'),
    ('precipitation', 'precipitation', 'mm'),
    ('wind_speed', 'wind_speed_10m', 'km/h'),
    ('weather_code', 'weather_code', 'wmo code'),
)
_CURRENT_VARIABLES = ','.join(api_key for _, api_key, _ in _FIELD_MAP)


class WeatherServiceError(Exception):
    """Base error raised when fetching or parsing weather data fails."""

    def __init__(self, message: str, *, status_code: int | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class WeatherInputError(WeatherServiceError):
    """Raised when latitude, longitude, or request options are invalid."""


class WeatherTimeoutError(WeatherServiceError):
    """Raised when the Open-Meteo Weather API request times out."""


class WeatherAPIError(WeatherServiceError):
    """Raised when Open-Meteo returns an HTTP error or cannot be reached."""


class WeatherInvalidResponseError(WeatherServiceError):
    """Raised when Open-Meteo returns invalid JSON or an unexpected structure."""


def _validate_coordinate(value: float, name: str, minimum: float, maximum: float) -> float:
    if isinstance(value, bool):
        raise WeatherInputError(f'{name} must be a numeric value.')
    try:
        numeric = float(value)
    except (TypeError, ValueError) as exc:
        raise WeatherInputError(f'{name} must be a numeric value.') from exc

    if not math.isfinite(numeric):
        raise WeatherInputError(f'{name} must be a finite number.')
    if numeric < minimum or numeric > maximum:
        raise WeatherInputError(f'{name} must be between {minimum} and {maximum}.')
    return numeric


def _normalize_timestamp(raw_time: str, utc_offset_seconds: Any) -> str:
    """Preserve timezone offsets and mark naive UTC responses explicitly."""
    if raw_time.endswith(('Z', 'z')):
        return raw_time[:-1] + '+00:00'

    try:
        parsed = datetime.fromisoformat(raw_time)
    except ValueError:
        return raw_time

    if parsed.tzinfo is None and utc_offset_seconds == 0:
        return parsed.replace(tzinfo=timezone.utc).isoformat()
    return raw_time


def _build_request_url(latitude: float, longitude: float) -> str:
    query = urlencode(
        {
            'latitude': latitude,
            'longitude': longitude,
            'current': _CURRENT_VARIABLES,
            'temperature_unit': 'celsius',
            'wind_speed_unit': 'kmh',
            'precipitation_unit': 'mm',
            'timezone': 'UTC',
        }
    )
    return f'{OPEN_METEO_WEATHER_URL}?{query}'


def _parse_response_payload(raw_bytes: bytes) -> dict[str, Any]:
    try:
        payload = json.loads(raw_bytes.decode('utf-8'))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise WeatherInvalidResponseError(
            'Open-Meteo Weather API returned an invalid JSON response.'
        ) from exc

    if not isinstance(payload, dict):
        raise WeatherInvalidResponseError(
            'Open-Meteo Weather API returned an unexpected response format.'
        )

    if payload.get('error') is True:
        raise WeatherAPIError('Open-Meteo Weather API reported an error for this request.')

    return payload


def _normalize_weather_payload(
    payload: dict[str, Any],
    requested_latitude: float,
    requested_longitude: float,
    fetched_at: str,
) -> dict[str, Any]:
    current = payload.get('current')
    current_units = payload.get('current_units')

    if not isinstance(current, dict) or not isinstance(current_units, dict):
        raise WeatherInvalidResponseError(
            'Open-Meteo Weather API response is missing current weather data or units.'
        )

    raw_time = current.get('time')
    if not isinstance(raw_time, str) or not raw_time.strip():
        raise WeatherInvalidResponseError(
            'Open-Meteo Weather API response is missing the observation timestamp.'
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


def fetch_current_weather(
    latitude: float,
    longitude: float,
    *,
    timeout: float = DEFAULT_TIMEOUT_SECONDS,
) -> dict[str, Any]:
    """Fetch current modeled weather conditions from Open-Meteo.

    Note: Open-Meteo `/v1/forecast` provides modeled/forecast values rather
    than direct local physical station measurements.

    Args:
        latitude: Geographic latitude in decimal degrees (-90 to 90).
        longitude: Geographic longitude in decimal degrees (-180 to 180).
        timeout: Request timeout in seconds (must be positive).

    Returns:
        Normalized dictionary with observation timestamp, fetch timestamp,
        source/origin metadata, location coordinates, and readings with units.

    Raises:
        WeatherInputError: If coordinates or timeout are invalid.
        WeatherTimeoutError: If the upstream request times out.
        WeatherAPIError: If the upstream API returns an HTTP error or is unreachable.
        WeatherInvalidResponseError: If JSON decoding or payload validation fails.
    """
    lat = _validate_coordinate(latitude, 'latitude', -90.0, 90.0)
    lon = _validate_coordinate(longitude, 'longitude', -180.0, 180.0)

    if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or not math.isfinite(timeout) or timeout <= 0:
        raise WeatherInputError('timeout must be a positive finite number.')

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
        raise WeatherAPIError(
            f'Open-Meteo Weather API returned HTTP {exc.code}.',
            status_code=exc.code,
        ) from exc
    except TimeoutError as exc:
        raise WeatherTimeoutError(
            'Open-Meteo Weather API request timed out.'
        ) from exc
    except URLError as exc:
        if isinstance(exc.reason, TimeoutError):
            raise WeatherTimeoutError(
                'Open-Meteo Weather API request timed out.'
            ) from exc
        raise WeatherAPIError(
            'Unable to reach the Open-Meteo Weather API.'
        ) from exc

    fetched_at = datetime.now(timezone.utc).isoformat()
    payload = _parse_response_payload(raw_bytes)
    return _normalize_weather_payload(payload, lat, lon, fetched_at)
