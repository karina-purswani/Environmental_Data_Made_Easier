from django.urls import path

from .reading_views import (
    EnvironmentalReadingListView,
    LatestReadingsView,
    ReadingHistoryView,
)

urlpatterns = [
    path('', EnvironmentalReadingListView.as_view(), name='reading-list'),
    path('latest/', LatestReadingsView.as_view(), name='reading-latest'),
    path('history/', ReadingHistoryView.as_view(), name='reading-history'),
]
