import csv
from datetime import datetime, timezone as dt_timezone
from io import StringIO

import requests
from django.core.management.base import BaseCommand

from market.models import OilPrice


FRED_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DCOILBRENTEU"


class Command(BaseCommand):
    help = "Importe l'historique de prix du Brent Crude depuis FRED"


    def add_arguments(self, parser):
        parser.add_argument(
            "--code",
            type=str,
            default="BRENT_CRUDE_USD"
        )


    def handle(self, *args, **options):

        code = options["code"]

        self.stdout.write("Téléchargement des données FRED...")

        try:
            response = requests.get(
                FRED_URL,
                timeout=(10,120),
                headers={
                    "User-Agent": "Mozilla/5.0"
                }
            )
            response.raise_for_status()
            with open("/tmp/fred_debug_csv", "w") as f:
                f.write(response.text)
            self.stdout.write("cvs sauvegarder dans /tmp/fred_debug.cvs")
        except requests.RequestException as exc:
            self.stderr.write(
                self.style.ERROR(
                    f"Erreur téléchargement FRED : {exc}"
                )
            )
            return


        self.stdout.write(
            f"Taille CSV reçue : {len(response.text)} caractères"
        )


        reader = csv.reader(StringIO(response.text))

        header = next(reader)

        self.stdout.write(
            f"Colonnes détectées : {header}"
        )


        created = 0
        skipped = 0


        for index, row in enumerate(reader):

            if index < 5:
                self.stdout.write(
                    f"Ligne test {row}"
                )


            if len(row) < 2:
                skipped += 1
                continue


            date_str = row[0].strip()
            value_str = row[1].strip()


            if value_str in (".", "", "NA"):
                skipped += 1
                continue


            try:

                date_obj = datetime.strptime(
                    date_str,
                    "%Y-%m-%d"
                ).replace(
                    tzinfo=dt_timezone.utc
                )


                price = float(value_str)


            except Exception as exc:

                self.stdout.write(
                    f"Ligne invalide {row} -> {exc}"
                )

                skipped += 1
                continue



            exists = OilPrice.objects.filter(
                code=code,
                fetched_at=date_obj,
                source="fred_historical"
            ).exists()


            if not exists:

                OilPrice.objects.create(
                    code=code,
                    price=price,
                    currency="USD",
                    source="fred_historical",
                    fetched_at=date_obj,
                    retrieved_at=date_obj
                )

                created += 1


        self.stdout.write(
            self.style.SUCCESS(
                f"{created} prix historiques importés, {skipped} lignes ignorées."
            )
        )