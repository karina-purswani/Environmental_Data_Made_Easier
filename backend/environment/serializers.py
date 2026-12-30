from rest_framework import serializers

from locations.serializers import LocationSerializer

from .models import DataSource, EnvironmentalParameter, EnvironmentalReading
from .quality_classifier import get_quality_info


class ReadingParameterSerializer(serializers.ModelSerializer):
    class Meta:
        model = EnvironmentalParameter
        fields = ('code', 'display_name', 'category', 'unit')
        read_only_fields = fields


class ReadingDataSourceSerializer(serializers.ModelSerializer):
    class Meta:
        model = DataSource
        fields = (
            'slug',
            'name',
            'source_type',
            'attribution_text',
            'documentation_url',
        )
        read_only_fields = fields


class EnvironmentalReadingSerializer(serializers.ModelSerializer):
    location = LocationSerializer(read_only=True)
    parameter = ReadingParameterSerializer(read_only=True)
    data_source = ReadingDataSourceSerializer(read_only=True)
    quality_label = serializers.SerializerMethodField()

    class Meta:
        model = EnvironmentalReading
        fields = (
            'id',
            'value',
            'unit',
            'recorded_at',
            'fetched_at',
            'interval_seconds',
            'data_origin',
            'data_origin_note',
            'quality_status',
            'quality_label',
            'quality_error_count',
            'quality_warning_count',
            'location',
            'parameter',
            'data_source',
        )
        read_only_fields = fields

    def get_quality_label(self, obj: EnvironmentalReading) -> str:
        return get_quality_info(obj.quality_status)['label']
