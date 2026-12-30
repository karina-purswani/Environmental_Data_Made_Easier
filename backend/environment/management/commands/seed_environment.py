from django.core.management.base import BaseCommand
from django.db import transaction

from environment.models import DataSource, EnvironmentalParameter
from environment.services.open_meteo_air_quality import (
    OPEN_METEO_AIR_QUALITY_URL,
    SOURCE_ATTRIBUTION as AIR_QUALITY_ATTRIBUTION,
)
from environment.services.open_meteo_weather import (
    OPEN_METEO_WEATHER_URL,
    SOURCE_ATTRIBUTION as WEATHER_ATTRIBUTION,
)
from environment.validation_rules import VARIABLE_RULES_BY_CATEGORY

PARAMETER_DISPLAY_NAMES: dict[str, str] = {
    'temperature': 'Temperature',
    'relative_humidity': 'Relative Humidity',
    'precipitation': 'Precipitation',
    'wind_speed': 'Wind Speed',
    'weather_code': 'Weather Code',
    'pm2_5': 'PM2.5',
    'pm10': 'PM10',
    'carbon_monoxide': 'Carbon Monoxide (CO)',
    'nitrogen_dioxide': 'Nitrogen Dioxide (NO2)',
    'sulphur_dioxide': 'Sulphur Dioxide (SO2)',
    'ozone': 'Ozone (O3)',
}

DATA_SOURCES: tuple[dict[str, object], ...] = (
    {
        'slug': 'open-meteo-weather',
        'defaults': {
            'name': 'Open-Meteo Weather API',
            'source_type': DataSource.SourceType.PUBLIC_API,
            'reference_url': OPEN_METEO_WEATHER_URL,
            'attribution_text': WEATHER_ATTRIBUTION,
            'documentation_url': 'https://open-meteo.com/en/docs',
            'is_active': True,
        },
    },
    {
        'slug': 'open-meteo-air-quality',
        'defaults': {
            'name': 'Open-Meteo Air Quality API',
            'source_type': DataSource.SourceType.PUBLIC_API,
            'reference_url': OPEN_METEO_AIR_QUALITY_URL,
            'attribution_text': AIR_QUALITY_ATTRIBUTION,
            'documentation_url': 'https://open-meteo.com/en/docs/air-quality-api',
            'is_active': True,
        },
    },
)


def _upsert_record(model, lookup: dict[str, object], defaults: dict[str, object]) -> str:
    """Create or update a record, reporting 'created', 'updated', or 'unchanged'."""
    instance, created = model.objects.get_or_create(**lookup, defaults=defaults)
    if created:
        return 'created'

    changed_fields = []
    for field, value in defaults.items():
        if getattr(instance, field) != value:
            setattr(instance, field, value)
            changed_fields.append(field)

    if changed_fields:
        instance.save(update_fields=changed_fields)
        return 'updated'

    return 'unchanged'


class Command(BaseCommand):
    help = (
        'Idempotently seed supported EnvironmentalParameter and Open-Meteo '
        'DataSource records using authoritative Phase 03 validation rules.'
    )

    @transaction.atomic
    def handle(self, *args, **options) -> None:
        param_counts = {'created': 0, 'updated': 0, 'unchanged': 0}
        source_counts = {'created': 0, 'updated': 0, 'unchanged': 0}

        for category, rules in VARIABLE_RULES_BY_CATEGORY.items():
            for code, rule in rules.items():
                defaults = {
                    'category': category,
                    'display_name': PARAMETER_DISPLAY_NAMES.get(
                        code,
                        code.replace('_', ' ').title(),
                    ),
                    'unit': rule.allowed_units[0],
                    'description': rule.description,
                    'min_valid_value': rule.min_value,
                    'max_valid_value': rule.max_value,
                    'integer_only': rule.integer_only,
                    'is_active': True,
                }
                outcome = _upsert_record(
                    EnvironmentalParameter,
                    {'code': code},
                    defaults,
                )
                param_counts[outcome] += 1

        for source_spec in DATA_SOURCES:
            outcome = _upsert_record(
                DataSource,
                {'slug': source_spec['slug']},
                source_spec['defaults'],
            )
            source_counts[outcome] += 1

        self.stdout.write(
            self.style.SUCCESS(
                'Seed completed:\n'
                f"  EnvironmentalParameter — created: {param_counts['created']}, "
                f"updated: {param_counts['updated']}, unchanged: {param_counts['unchanged']}\n"
                f"  DataSource — created: {source_counts['created']}, "
                f"updated: {source_counts['updated']}, unchanged: {source_counts['unchanged']}"
            )
        )
