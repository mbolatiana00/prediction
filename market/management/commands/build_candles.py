from datetime import timedelta, timezone as dt_timezone
from django.core.management.base import BaseCommand
from django.utils import timezone

from market.models import OilPrice, OilPriceCandle

INTERVAL_MINUTES = {"1s":1,"1m": 1, "15m": 15, "1h": 60, "1d": 1440}


class Command(BaseCommand):
    help = "Agrège les points OilPrice en bougies OHLC."

    def add_arguments(self, parser):
        parser.add_argument("--code", type=str, default="BRENT_CRUDE_USD")
        parser.add_argument("--interval", type=str, default="1h", choices=INTERVAL_MINUTES.keys())

    def handle(self, *args, **options):
        code = options["code"]
        interval = options["interval"]
        minutes = INTERVAL_MINUTES[interval]

        points = OilPrice.objects.filter(code=code).order_by("retrieved_at")
        if not points.exists():
            self.stdout.write(self.style.WARNING("Aucune donnée à agréger."))
            return

        buckets = {}
        for p in points:
            # arrondit le timestamp au début de la période
            epoch_minutes = int(p.retrieved_at.timestamp() // 60)
            bucket_minutes = (epoch_minutes // minutes) * minutes
            bucket_start = timezone.datetime.fromtimestamp(
                bucket_minutes * 60, tz=dt_timezone.utc
            )
            buckets.setdefault(bucket_start, []).append(float(p.price))

        created, updated = 0, 0
        for period_start, prices in buckets.items():
            obj, was_created = OilPriceCandle.objects.update_or_create(
                code=code, period_start=period_start, interval=interval,
                defaults={
                    "open": prices[0],
                    "high": max(prices),
                    "low": min(prices),
                    "close": prices[-1],
                    "tick_count": len(prices),
                },
            )
            created += was_created
            updated += not was_created

        self.stdout.write(self.style.SUCCESS(
            f"{created} bougies créées, {updated} mises à jour."
        ))