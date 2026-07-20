from django.contrib import admin

from .models import OilPrice

@admin.register(OilPrice)
class OilPriceAdmin(admin.ModelAdmin):
    list_display = ("code", "price", "currency", "fetched_at", "retrieved_at")
    list_filter = ("code", "currency")
    ordering = ("-fetched_at",)