from django.contrib import admin

from .models import DataSource, EnvironmentalParameter, EnvironmentalReading


@admin.register(EnvironmentalParameter)
class EnvironmentalParameterAdmin(admin.ModelAdmin):
    list_display = (
        'code',
        'display_name',
        'category',
        'unit',
        'min_valid_value',
        'max_valid_value',
        'integer_only',
        'is_active',
    )
    list_filter = ('category', 'integer_only', 'is_active')
    search_fields = ('code', 'display_name', 'unit', 'description')


@admin.register(DataSource)
class DataSourceAdmin(admin.ModelAdmin):
    list_display = (
        'slug',
        'name',
        'source_type',
        'is_active',
        'created_at',
    )
    list_filter = ('source_type', 'is_active')
    search_fields = ('slug', 'name', 'attribution_text', 'reference_url')
    readonly_fields = ('created_at',)


@admin.register(EnvironmentalReading)
class EnvironmentalReadingAdmin(admin.ModelAdmin):
    list_display = (
        'parameter',
        'value',
        'unit',
        'location',
        'data_source',
        'data_origin',
        'quality_status',
        'recorded_at',
        'fetched_at',
    )
    list_filter = (
        'quality_status',
        'data_origin',
        'parameter__category',
        'parameter',
        'data_source',
    )
    search_fields = (
        'location__name',
        'location__display_name',
        'parameter__code',
        'parameter__display_name',
        'data_source__slug',
        'data_source__name',
    )
    readonly_fields = ('created_at',)
    date_hierarchy = 'recorded_at'
    list_select_related = ('location', 'parameter', 'data_source')
