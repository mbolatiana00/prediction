from django.db import models

# Create your models here.
class TrainingRun(models.Model):

    STATUS_CHOICES = [
        ("running", "En cours"),
        ("success", "Reussi"),
        ("failed", "Echoue"),
    ]
    started_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="running")

    seq_length = models.IntegerField()
    epochs = models.IntegerField()
    batch_size = models.IntegerField()

    train_samples = models.IntegerField(null=True, blank=True)
    val_loss = models.FloatField(null=True, blank=True)
    val_mae = models.FloatField(null=True, blank=True)

    model_path = models.CharField(max_length=255, null=True, blank=True)
    scaler_path = models.CharField(max_length=255, null=True, blank=True)

    error_message = models.TextField(null=True, blank=True)

    class Meta:
        ordering = ["-started_at"]

    def __str__(self):
        return f"TrainingRun #{self.id} - {self.status} @ {self.started_at}"