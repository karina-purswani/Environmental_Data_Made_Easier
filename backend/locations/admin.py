from django.contrib import admin

from .models import Location


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'display_name',
        'latitude',
        'longitude',
        'administrative_area',
        'is_active',
        'updated_at',
    )
    list_filter = ('is_active', 'administrative_area')
    search_fields = ('name', 'display_name', 'administrative_area')
    readonly_fields = ('created_at', 'updated_at')
