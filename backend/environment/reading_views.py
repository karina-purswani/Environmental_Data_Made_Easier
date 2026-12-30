from datetime import datetime, time, timezone

from rest_framework import status
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from locations.models import Location
from locations.serializers import LocationSerializer

from .models import EnvironmentalParameter, EnvironmentalReading
from .serializers import (
    EnvironmentalReadingSerializer,
    ReadingParameterSerializer,
)
from .validation_rules import (
    QUALITY_GREEN,
    QUALITY_RED,
    QUALITY_YELLOW,
    SUPPORTED_CATEGORIES,
    parse_iso_timestamp,
)

_VALID_QUALITY_STATUSES = (QUALITY_GREEN, QUALITY_YELLOW, QUALITY_RED)


class ReadingPagination(PageNumberPagination):
    page_size = 20


def _parse_date_param(
    raw_value: str,
    *,
    is_end: bool,
) -> tuple[datetime | None, str | None]:
    trimmed = raw_value.strip()
    if not trimmed:
        return None, 'Value must be a valid ISO 8601 date or datetime.'

    parsed, is_aware = parse_iso_timestamp(trimmed)
    if parsed is None:
        return None, 'Value must be a valid ISO 8601 date or datetime.'

    is_date_only = 'T' not in trimmed and 't' not in trimmed and ' ' not in trimmed
    if is_date_only and is_end:
        parsed = datetime.combine(parsed.date(), time.max)

    if not is_aware:
        parsed = parsed.replace(tzinfo=timezone.utc)

    return parsed, None


def _parse_filters(query_params) -> tuple[dict, dict[str, str]]:
    filters: dict = {}
    errors: dict[str, str] = {}

    if 'location' in query_params:
        raw_location = query_params.get('location', '').strip()
        if not (raw_location.isascii() and raw_location.isdigit()) or int(raw_location) <= 0:
            errors['location'] = 'location must be a positive integer ID.'
        else:
            filters['location_id'] = int(raw_location)

    if 'parameter' in query_params:
        raw_parameter = query_params.get('parameter', '').strip()
        if not raw_parameter:
            errors['parameter'] = 'parameter must be a non-empty parameter code.'
        else:
            filters['parameter__code'] = raw_parameter

    if 'category' in query_params:
        raw_category = query_params.get('category', '').strip()
        if raw_category not in SUPPORTED_CATEGORIES:
            errors['category'] = (
                f"category must be one of: {', '.join(SUPPORTED_CATEGORIES)}."
            )
        else:
            filters['parameter__category'] = raw_category

    if 'quality_status' in query_params:
        raw_quality = query_params.get('quality_status', '').strip()
        if raw_quality not in _VALID_QUALITY_STATUSES:
            errors['quality_status'] = (
                f"quality_status must be one of: {', '.join(_VALID_QUALITY_STATUSES)}."
            )
        else:
            filters['quality_status'] = raw_quality
    else:
        # Default public query excludes red-quality records.
        filters['quality_status__in'] = [QUALITY_GREEN, QUALITY_YELLOW]

    start_dt = None
    if 'start_date' in query_params:
        start_dt, start_error = _parse_date_param(
            query_params.get('start_date', ''),
            is_end=False,
        )
        if start_error:
            errors['start_date'] = start_error
        else:
            filters['recorded_at__gte'] = start_dt

    end_dt = None
    if 'end_date' in query_params:
        end_dt, end_error = _parse_date_param(
            query_params.get('end_date', ''),
            is_end=True,
        )
        if end_error:
            errors['end_date'] = end_error
        else:
            filters['recorded_at__lte'] = end_dt

    if start_dt is not None and end_dt is not None and start_dt > end_dt:
        errors['date_range'] = 'start_date must be earlier than or equal to end_date.'

    return filters, errors


class EnvironmentalReadingListView(APIView):
    """Read-only endpoint for querying stored environmental readings."""

    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request):
        filters, errors = _parse_filters(request.query_params)
        if errors:
            return Response(
                {
                    'status': 'error',
                    'error': {
                        'code': 'INVALID_FILTERS',
                        'message': 'Invalid query parameters.',
                        'details': errors,
                    },
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        queryset = (
            EnvironmentalReading.objects.select_related(
                'location',
                'parameter',
                'data_source',
            )
            .filter(
                location__is_active=True,
                parameter__is_active=True,
                **filters,
            )
            .order_by('-recorded_at', '-id')
        )

        paginator = ReadingPagination()
        page = paginator.paginate_queryset(queryset, request, view=self)
        serializer = EnvironmentalReadingSerializer(page, many=True)

        return Response(
            {
                'status': 'ok',
                'count': paginator.page.paginator.count,
                'next': paginator.get_next_link(),
                'previous': paginator.get_previous_link(),
                'results': serializer.data,
            },
            status=status.HTTP_200_OK,
        )


class LatestReadingsView(APIView):
    """Read-only endpoint returning the latest reading per parameter for a location."""

    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request):
        raw_location = request.query_params.get('location')
        if raw_location is None or not raw_location.strip():
            return Response(
                {
                    'status': 'error',
                    'error': {
                        'code': 'INVALID_FILTERS',
                        'message': 'A valid location ID is required.',
                        'details': {'location': 'location query parameter is required.'},
                    },
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        trimmed = raw_location.strip()
        if not (trimmed.isascii() and trimmed.isdigit()) or int(trimmed) <= 0:
            return Response(
                {
                    'status': 'error',
                    'error': {
                        'code': 'INVALID_FILTERS',
                        'message': 'A valid location ID is required.',
                        'details': {'location': 'location must be a positive integer ID.'},
                    },
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        location_id = int(trimmed)
        location = Location.objects.filter(pk=location_id, is_active=True).first()
        if location is None:
            return Response(
                {
                    'status': 'error',
                    'error': {
                        'code': 'LOCATION_NOT_FOUND',
                        'message': 'Active location not found.',
                        'details': {'location': f'No active location found with id {location_id}.'},
                    },
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        latest_readings = list(
            EnvironmentalReading.objects.select_related(
                'location',
                'parameter',
                'data_source',
            )
            .filter(
                location=location,
                parameter__is_active=True,
                quality_status__in=[QUALITY_GREEN, QUALITY_YELLOW],
            )
            .order_by('parameter_id', '-recorded_at', '-id')
            .distinct('parameter_id')
        )
        latest_readings.sort(key=lambda r: (r.parameter.category, r.parameter.code))

        serializer = EnvironmentalReadingSerializer(latest_readings, many=True)
        return Response(
            {
                'status': 'ok',
                'location': LocationSerializer(location).data,
                'count': len(serializer.data),
                'results': serializer.data,
            },
            status=status.HTTP_200_OK,
        )


class ReadingHistoryView(APIView):
    """Read-only chronological history endpoint for one location and parameter."""

    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request):
        errors: dict[str, str] = {}

        raw_location = request.query_params.get('location')
        location_id = None
        if raw_location is None or not raw_location.strip():
            errors['location'] = 'location query parameter is required.'
        else:
            trimmed_location = raw_location.strip()
            if not (trimmed_location.isascii() and trimmed_location.isdigit()) or int(trimmed_location) <= 0:
                errors['location'] = 'location must be a positive integer ID.'
            else:
                location_id = int(trimmed_location)

        raw_parameter = request.query_params.get('parameter')
        parameter_code = None
        if raw_parameter is None or not raw_parameter.strip():
            errors['parameter'] = 'parameter query parameter is required.'
        else:
            parameter_code = raw_parameter.strip()

        filters: dict = {
            'quality_status__in': [QUALITY_GREEN, QUALITY_YELLOW],
        }

        start_dt = None
        if 'start_date' in request.query_params:
            start_dt, start_error = _parse_date_param(
                request.query_params.get('start_date', ''),
                is_end=False,
            )
            if start_error:
                errors['start_date'] = start_error
            else:
                filters['recorded_at__gte'] = start_dt

        end_dt = None
        if 'end_date' in request.query_params:
            end_dt, end_error = _parse_date_param(
                request.query_params.get('end_date', ''),
                is_end=True,
            )
            if end_error:
                errors['end_date'] = end_error
            else:
                filters['recorded_at__lte'] = end_dt

        if start_dt is not None and end_dt is not None and start_dt > end_dt:
            errors['date_range'] = 'start_date must be earlier than or equal to end_date.'

        if errors:
            return Response(
                {
                    'status': 'error',
                    'error': {
                        'code': 'INVALID_FILTERS',
                        'message': 'Invalid query parameters.',
                        'details': errors,
                    },
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        location = Location.objects.filter(pk=location_id, is_active=True).first()
        if location is None:
            return Response(
                {
                    'status': 'error',
                    'error': {
                        'code': 'LOCATION_NOT_FOUND',
                        'message': 'Active location not found.',
                        'details': {'location': f'No active location found with id {location_id}.'},
                    },
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        parameter = EnvironmentalParameter.objects.filter(
            code=parameter_code,
            is_active=True,
        ).first()
        if parameter is None:
            return Response(
                {
                    'status': 'error',
                    'error': {
                        'code': 'PARAMETER_NOT_FOUND',
                        'message': 'Active parameter not found.',
                        'details': {'parameter': f'No active parameter found with code "{parameter_code}".'},
                    },
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        queryset = (
            EnvironmentalReading.objects.select_related(
                'location',
                'parameter',
                'data_source',
            )
            .filter(location=location, parameter=parameter, **filters)
            .order_by('recorded_at', 'id')
        )

        paginator = ReadingPagination()
        page = paginator.paginate_queryset(queryset, request, view=self)
        serializer = EnvironmentalReadingSerializer(page, many=True)

        return Response(
            {
                'status': 'ok',
                'location': LocationSerializer(location).data,
                'parameter': ReadingParameterSerializer(parameter).data,
                'count': paginator.page.paginator.count,
                'next': paginator.get_next_link(),
                'previous': paginator.get_previous_link(),
                'results': serializer.data,
            },
            status=status.HTTP_200_OK,
        )
