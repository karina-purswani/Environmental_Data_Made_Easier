from decimal import Decimal

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Q


class Location(models.Model):
    """Saved geographic location associated with environmental readings."""

    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=150)
    display_name = models.CharField(max_length=255)
    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        validators=[
            MinValueValidator(Decimal('-90')),
            MaxValueValidator(Decimal('90')),
        ],
    )
    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        validators=[
            MinValueValidator(Decimal('-180')),
            MaxValueValidator(Decimal('180')),
        ],
    )
    administrative_area = models.CharField(max_length=150, blank=True, default='')
    elevation_m = models.FloatField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name', 'id']
        constraints = [
            models.CheckConstraint(
                condition=Q(latitude__gte=Decimal('-90')) & Q(latitude__lte=Decimal('90')),
                name='location_latitude_range',
            ),
            models.CheckConstraint(
                condition=Q(longitude__gte=Decimal('-180')) & Q(longitude__lte=Decimal('180')),
                name='location_longitude_range',
            ),
            models.UniqueConstraint(
                fields=['latitude', 'longitude'],
                name='unique_location_coordinates',
            ),
        ]
        indexes = [
            models.Index(fields=['name'], name='idx_location_name'),
        ]

    def __str__(self) -> str:
        return f'{self.display_name} ({self.latitude}, {self.longitude})'
