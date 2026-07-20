from django.core.management.base import BaseCommand

from prediction.services.predictor import OilPricePredictor, PredictionError


class Command(BaseCommand):
    help = "Génère une prédiction du prochain prix du pétrole à partir du dernier modèle entraîné."

    def add_arguments(self, parser):
        parser.add_argument("--code", type=str, default="BRENT_CRUDE_USD")

    def handle(self, *args, **options):
        try:
            predictor = OilPricePredictor(code=options["code"])
            prediction = predictor.predict_next()
        except PredictionError as exc:
            self.stderr.write(self.style.ERROR(str(exc)))
            return

        self.stdout.write(self.style.SUCCESS(
            f"Dernier prix connu: {prediction.last_known_price} "
            f"({prediction.last_known_at})\n"
            f"Prix prédit: {prediction.predicted_price}"
        ))