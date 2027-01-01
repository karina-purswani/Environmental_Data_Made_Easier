import math
from typing import Any

from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .air_quality_validator import validate_air_quality_data
from .quality_classifier import classify_data_quality
from .services import (
    AirQualityAPIError,
    AirQualityInputError,
    AirQualityInvalidResponseError,
    AirQualityTimeoutError,
    WeatherAPIError,
    WeatherInputError,
    WeatherInvalidResponseError,
    WeatherTimeoutError,
    fetch_current_air_quality,
    fetch_current_weather,
)
from .weather_validator import validate_weather_data

_WEATHER_ORIGIN_NOTE = (
    'Modeled/forecast weather data from Open-Meteo, '
    'not direct local physical station measurements.'
)
_AIR_QUALITY_ORIGIN_NOTE = (
    'Modeled atmospheric composition data from Open-Meteo, '
    'not direct local monitoring-station measurements.'
)


def _parse_coordinate_param(
    query_params,
    name: str,
    minimum: float,
    maximum: float,
) -> tuple[float | None, str | None]:
    raw_value = query_params.get(name)
    if raw_value is None or not raw_value.strip():
        return None, f'{name} query parameter is required.'

    try:
        numeric = float(raw_value.strip())
    except ValueError:
        return None, f'{name} must be a valid number.'

    if not math.isfinite(numeric):
        return None, f'{name} must be a finite number.'

    if numeric < minimum or numeric > maximum:
        return None, f'{name} must be between {minimum} and {maximum}.'

    return numeric, None


def _extract_coordinates(query_params) -> tuple[float | None, float | None, dict[str, str]]:
    errors: dict[str, str] = {}
    latitude, lat_error = _parse_coordinate_param(query_params, 'latitude', -90.0, 90.0)
    if lat_error:
        errors['latitude'] = lat_error

    longitude, lon_error = _parse_coordinate_param(query_params, 'longitude', -180.0, 180.0)
    if lon_error:
        errors['longitude'] = lon_error

    return latitude, longitude, errors


def _build_success_response(
    payload: dict[str, Any],
    *,
    category: str,
    default_origin_note: str,
    validator,
) -> Response:
    readings = {
        key: {
            'value': reading.get('value') if isinstance(reading, dict) else None,
            'unit': reading.get('unit') if isinstance(reading, dict) else None,
        }
        for key, reading in (payload.get('readings') or {}).items()
    }

    record = {
        'status': 'ok',
        'category': category,
        'source': payload.get('source'),
        'data_origin': payload.get('data_origin'),
        'data_origin_note': payload.get('data_origin_note') or default_origin_note,
        'attribution': payload.get('attribution'),
        'location': payload.get('location'),
        'observed_at': payload.get('observed_at'),
        'fetched_at': payload.get('fetched_at'),
        'timezone': payload.get('timezone'),
        'interval_seconds': payload.get('interval_seconds'),
        'readings': readings,
    }

    validation_result = validator(record)
    quality = classify_data_quality(validation_result)

    return Response(
        {
            **record,
            'data_quality': {
                'status': quality['status'],
                'label': quality['label'],
                'meaning': quality['meaning'],
                'is_usable': quality['is_usable'],
                'error_count': quality['error_count'],
                'warning_count': quality['warning_count'],
            },
        },
        status=status.HTTP_200_OK,
    )


def _build_error_response(
    code: str,
    message: str,
    http_status: int,
    *,
    details: dict[str, str] | None = None,
) -> Response:
    return Response(
        {
            'status': 'error',
            'error': {
                'code': code,
                'message': message,
                'details': details,
            },
        },
        status=http_status,
    )


class CurrentWeatherView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request):
        latitude, longitude, errors = _extract_coordinates(request.query_params)
        if errors:
            return _build_error_response(
                'INVALID_COORDINATES',
                'Invalid latitude or longitude query parameters.',
                status.HTTP_400_BAD_REQUEST,
                details=errors,
            )

        try:
            data = fetch_current_weather(latitude, longitude)
        except WeatherInputError:
            return _build_error_response(
                'INVALID_COORDINATES',
                'Invalid latitude or longitude values.',
                status.HTTP_400_BAD_REQUEST,
            )
        except WeatherTimeoutError:
            return _build_error_response(
                'PROVIDER_TIMEOUT',
                'Weather data provider timed out. Please try again.',
                status.HTTP_504_GATEWAY_TIMEOUT,
            )
        except WeatherInvalidResponseError:
            return _build_error_response(
                'PROVIDER_INVALID_RESPONSE',
                'Weather data provider returned an invalid response.',
                status.HTTP_502_BAD_GATEWAY,
            )
        except WeatherAPIError:
            return _build_error_response(
                'PROVIDER_UNAVAILABLE',
                'Unable to retrieve weather data from the provider.',
                status.HTTP_502_BAD_GATEWAY,
            )

        return _build_success_response(
            data,
            category='weather',
            default_origin_note=_WEATHER_ORIGIN_NOTE,
            validator=validate_weather_data,
        )


class CurrentAirQualityView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request):
        latitude, longitude, errors = _extract_coordinates(request.query_params)
        if errors:
            return _build_error_response(
                'INVALID_COORDINATES',
                'Invalid latitude or longitude query parameters.',
                status.HTTP_400_BAD_REQUEST,
                details=errors,
            )

        try:
            data = fetch_current_air_quality(latitude, longitude)
        except AirQualityInputError:
            return _build_error_response(
                'INVALID_COORDINATES',
                'Invalid latitude or longitude values.',
                status.HTTP_400_BAD_REQUEST,
            )
        except AirQualityTimeoutError:
            return _build_error_response(
                'PROVIDER_TIMEOUT',
                'Air quality data provider timed out. Please try again.',
                status.HTTP_504_GATEWAY_TIMEOUT,
            )
        except AirQualityInvalidResponseError:
            return _build_error_response(
                'PROVIDER_INVALID_RESPONSE',
                'Air quality data provider returned an invalid response.',
                status.HTTP_502_BAD_GATEWAY,
            )
        except AirQualityAPIError:
            return _build_error_response(
                'PROVIDER_UNAVAILABLE',
                'Unable to retrieve air quality data from the provider.',
                status.HTTP_502_BAD_GATEWAY,
            )

        return _build_success_response(
            data,
            category='air_quality',
            default_origin_note=_AIR_QUALITY_ORIGIN_NOTE,
            validator=validate_air_quality_data,
        )
