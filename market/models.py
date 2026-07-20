from django.db import models


class OilPrice(models.Model):
    price = models.DecimalField(max_digits=12, decimal_places=4)
    currency = models.CharField(max_length=10, default="USD")
    code = models.CharField(max_length=20, default="WTI_USD")
    source = models.CharField(max_length=20, default="oilpriceapi")
    fetched_at = models.DateTimeField()
    retrieved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-retrieved_at"]
        indexes = [
            models.Index(fields=["retrieved_at"]),
            models.Index(fields=["code"]),
        ]

    def __str__(self):
        return f"{self.code} - {self.price} {self.currency} @ {self.retrieved_at}"




class OilPriceCandle(models.Model):
    """Bougie OHLC agrégée à partir des points OilPrice sur une période donnée."""

    code = models.CharField(max_length=20, default="BRENT_CRUDE_USD")
    period_start = models.DateTimeField()  # début de la bougie (ex: début de l'heure)
    interval = models.CharField(max_length=10, default="1h")  # "1m", "15m", "1h", "1d"

    open = models.DecimalField(max_digits=12, decimal_places=4)
    high = models.DecimalField(max_digits=12, decimal_places=4)
    low = models.DecimalField(max_digits=12, decimal_places=4)
    close = models.DecimalField(max_digits=12, decimal_places=4)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-period_start"]
        unique_together = ("code", "period_start", "interval")

    def __str__(self):
        return f"{self.code} {self.interval} @ {self.period_start}: O{self.open} H{self.high} L{self.low} C{self.close}"