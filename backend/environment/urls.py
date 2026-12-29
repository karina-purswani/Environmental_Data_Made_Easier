from django.urls import path

from .views import CurrentAirQualityView, CurrentWeatherView

urlpatterns = [
    path('weather/', CurrentWeatherView.as_view(), name='current-weather'),
    path('air-quality/', CurrentAirQualityView.as_view(), name='current-air-quality'),
]
