from django.contrib import admin

from .models import Prediction


@admin.register(Prediction)
class PredictionAdmin(admin.ModelAdmin):
    list_display = (
        "code", "predicted_price", "last_known_price",
        "last_known_at", "created_at", "training_run",
    )
    list_filter = ("code",)
    ordering = ("-created_at",)