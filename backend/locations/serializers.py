from rest_framework import serializers

from .models import Location


class LocationSerializer(serializers.ModelSerializer):
    latitude = serializers.DecimalField(
        max_digits=9,
        decimal_places=6,
        coerce_to_string=False,
        read_only=True,
    )
    longitude = serializers.DecimalField(
        max_digits=9,
        decimal_places=6,
        coerce_to_string=False,
        read_only=True,
    )

    class Meta:
        model = Location
        fields = (
            'id',
            'name',
            'display_name',
            'latitude',
            'longitude',
            'administrative_area',
            'elevation_m',
        )
        read_only_fields = fields
