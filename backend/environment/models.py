from django.db import models
from django.db.models import F, Q

from .validation_rules import (
    CATEGORY_AIR_QUALITY,
    CATEGORY_WEATHER,
    QUALITY_GREEN,
    QUALITY_RED,
    QUALITY_YELLOW,
)


class EnvironmentalParameter(models.Model):
    """Catalog metadata for a supported environmental measurement parameter.

    Range fields (`min_valid_value`, `max_valid_value`) are descriptive metadata
    only (reflecting broad physical plausibility, not health thresholds) and do
    not replace the authoritative Phase 03 validation rules in `validation_rules.py`.
    """

    class Category(models.TextChoices):
        WEATHER = CATEGORY_WEATHER, 'Weather'
        AIR_QUALITY = CATEGORY_AIR_QUALITY, 'Air Quality'

    id = models.BigAutoField(primary_key=True)
    code = models.CharField(max_length=50, unique=True)
    category = models.CharField(max_length=20, choices=Category.choices)
    display_name = models.CharField(max_length=100)
    unit = models.CharField(max_length=30)
    description = models.TextField(blank=True, default='')
    min_valid_value = models.FloatField(
        null=True,
        blank=True,
        help_text='Descriptive physical lower bound only; not an environmental health limit.',
    )
    max_valid_value = models.FloatField(
        null=True,
        blank=True,
        help_text='Descriptive physical upper bound only; not an environmental health limit.',
    )
    integer_only = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['category', 'code']
        constraints = [
            models.CheckConstraint(
                condition=Q(category__in=[CATEGORY_WEATHER, CATEGORY_AIR_QUALITY]),
                name='env_parameter_valid_category',
            ),
            models.CheckConstraint(
                condition=(
                    Q(min_valid_value__isnull=True)
                    | Q(max_valid_value__isnull=True)
                    | Q(min_valid_value__lte=F('max_valid_value'))
                ),
                name='env_parameter_min_lte_max',
            ),
        ]
        indexes = [
            models.Index(fields=['category'], name='idx_env_parameter_category'),
        ]

    def __str__(self) -> str:
        return f'{self.display_name} ({self.code}, {self.unit})'


class DataSource(models.Model):
    """Metadata for an environmental data provider or submission channel.

    Never store API keys, tokens, passwords, or other secrets in this model.
    """

    class SourceType(models.TextChoices):
        PUBLIC_API = 'public_api', 'Public API'
        PUBLIC_DATASET = 'public_dataset', 'Public Dataset'
        OFFICIAL_STATION = 'official_station', 'Official Station'
        CITIZEN_SUBMISSION = 'citizen_submission', 'Citizen Submission'

    id = models.BigAutoField(primary_key=True)
    slug = models.SlugField(max_length=50, unique=True)
    name = models.CharField(max_length=120)
    source_type = models.CharField(max_length=30, choices=SourceType.choices)
    reference_url = models.URLField(
        blank=True,
        default='',
        help_text='Public endpoint or reference URL only; do not store secrets or keys.',
    )
    attribution_text = models.TextField(blank=True, default='')
    documentation_url = models.URLField(blank=True, default='')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name', 'slug']
        constraints = [
            models.CheckConstraint(
                condition=Q(
                    source_type__in=[
                        'public_api',
                        'public_dataset',
                        'official_station',
                        'citizen_submission',
                    ]
                ),
                name='env_datasource_valid_source_type',
            ),
        ]

    def __str__(self) -> str:
        return f'{self.name} ({self.slug})'


class EnvironmentalReading(models.Model):
    """Stored environmental reading with source, origin, and data-quality metadata.

    Concept separation:
    - `quality_status` tracks record validation quality only (`green`/`yellow`/`red`),
      never whether the environmental condition is good or bad.
    - Freshness is derived dynamically from `recorded_at` and `fetched_at` rather
      than stored as a stale-status column.
    - `value` is nullable so missing/unavailable readings remain NULL and are
      never fabricated.
    """

    class DataOrigin(models.TextChoices):
        MODELED_FORECAST = 'modeled_forecast', 'Modeled Forecast'
        MODELED_DATA = 'modeled_data', 'Modeled Data'
        PUBLIC_DATASET = 'public_dataset', 'Public Dataset'
        OFFICIAL_STATION = 'official_station', 'Official Station'
        CITIZEN_OBSERVATION = 'citizen_observation', 'Citizen Observation'

    class QualityStatus(models.TextChoices):
        GREEN = QUALITY_GREEN, 'Usable'
        YELLOW = QUALITY_YELLOW, 'Needs attention'
        RED = QUALITY_RED, 'Not for use'

    id = models.BigAutoField(primary_key=True)
    location = models.ForeignKey(
        'locations.Location',
        on_delete=models.PROTECT,
        related_name='readings',
    )
    parameter = models.ForeignKey(
        EnvironmentalParameter,
        on_delete=models.PROTECT,
        related_name='readings',
    )
    data_source = models.ForeignKey(
        DataSource,
        on_delete=models.PROTECT,
        related_name='readings',
    )
    value = models.FloatField(null=True, blank=True)
    unit = models.CharField(
        max_length=30,
        help_text='Snapshot of the unit recorded with this measurement.',
    )
    data_origin = models.CharField(max_length=30, choices=DataOrigin.choices)
    data_origin_note = models.CharField(max_length=255, blank=True, default='')
    quality_status = models.CharField(max_length=10, choices=QualityStatus.choices)
    quality_error_count = models.PositiveIntegerField(default=0)
    quality_warning_count = models.PositiveIntegerField(default=0)
    validation_notes = models.JSONField(
        default=list,
        blank=True,
        help_text='Internal validation issue audit list; do not expose raw details publicly.',
    )
    recorded_at = models.DateTimeField()
    fetched_at = models.DateTimeField()
    interval_seconds = models.PositiveIntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-recorded_at', 'id']
        constraints = [
            models.UniqueConstraint(
                fields=['location', 'parameter', 'data_source', 'recorded_at'],
                name='unique_env_reading_per_source_time',
            ),
            models.CheckConstraint(
                condition=Q(
                    quality_status__in=[QUALITY_GREEN, QUALITY_YELLOW, QUALITY_RED]
                ),
                name='env_reading_valid_quality_status',
            ),
            models.CheckConstraint(
                condition=Q(
                    data_origin__in=[
                        'modeled_forecast',
                        'modeled_data',
                        'public_dataset',
                        'official_station',
                        'citizen_observation',
                    ]
                ),
                name='env_reading_valid_data_origin',
            ),
        ]
        indexes = [
            models.Index(
                fields=['location', 'parameter', '-recorded_at'],
                name='idx_reading_loc_param_time',
            ),
            models.Index(
                fields=['quality_status', '-recorded_at'],
                name='idx_reading_quality_time',
            ),
            models.Index(
                fields=['data_source', '-recorded_at'],
                name='idx_reading_source_time',
            ),
            models.Index(
                fields=['-recorded_at'],
                name='idx_reading_recorded_at',
            ),
        ]

    def __str__(self) -> str:
        value_display = (
            f'{self.value} {self.unit}'
            if self.value is not None
            else f'null {self.unit}'
        )
        ts = self.recorded_at.isoformat() if self.recorded_at else 'unscheduled'
        return f'{self.parameter.code}={value_display} @ {self.location.name} ({ts})'
