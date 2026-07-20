from django.db import models
from training.models import TrainingRun
# Create your models here.

class Prediction(models.Model):
    training_run =models.ForeignKey(
        TrainingRun, on_delete=models.CASCADE, related_name="predictions"
    )
    code =models.CharField(max_length=20, default="BREND_CRUDE_USD")
    last_known_price = models.DecimalField(max_digits=12, decimal_places=4)
    last_known_at = models.DateTimeField()

    predicted_price = models.DecimalField(max_digits=12, decimal_places=4)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
    def __str__(self):
        return f"Prédiction {self.code}: {self.predicted_price} (base: {self.training_run_id})"

