from django.core.management.base import BaseCommand

from market.models import OilPrice
from market.services.oilprice_client import OilPriceAPIError, OilPriceClient
#import market.models

#import market.services.oilprice_client

class Command(BaseCommand):

    help = "Recupere le dernier prix du petrole"
    def add_arguments(self, parser):

        parser.add_argument(
            "--code",
            type=str,
            default=None,
            help ="code du prix a recupere",
        )
    def handle(self, *args, **options):
        client = OilPriceClient()
        try:
           raw = client.fetch_latest(by_code=options.get("code"))
           parsed = client.parse_response(raw)
        except OilPriceAPIError as exc:
           self.stderr.write(self.style.ERROR(f"Échec de récupération: {exc}"))
           return
        
        obj = OilPrice.objects.create(
            code=parsed["code"],
            fetched_at=parsed["fetched_at"],
            price=parsed["price"],
            currency=parsed["currency"],
        )
        self.stdout.write(self.style.SUCCESS(f"Nouveau prix enregistré: {obj}"))
