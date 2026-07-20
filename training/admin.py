from django.contrib import admin

from .models import TrainingRun


@admin.register(TrainingRun)
class TrainingRunAdmin(admin.ModelAdmin):
    list_display = (
        "id", "status", "started_at", "finished_at",
        "val_loss", "val_mae", "train_samples",
    )
    list_filter = ("status",)
    readonly_fields = [f.name for f in TrainingRun._meta.fields]