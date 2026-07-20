from django.urls import path

from . import views

app_name = "dashboard"

urlpatterns = [
    path("", views.index, name="index"),
    path("data/", views.dashboard_data, name="data"),
    path("candles/", views.candles_data, name="candles"),
]