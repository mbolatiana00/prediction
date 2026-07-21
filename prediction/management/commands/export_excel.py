import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.chart import LineChart, Reference
from django.core.management.base import BaseCommand
from django.conf import settings

from market.models import OilPrice, OilPriceCandle
from prediction.models import Prediction
from training.models import TrainingRun


HEADER_FONT = Font(name="Arial", bold=True, color="FFFFFF")
HEADER_FILL = PatternFill(start_color="1F2937", end_color="1F2937", fill_type="solid")
BASE_FONT = Font(name="Arial")


class Command(BaseCommand):
    help = "Exporte les prix, bougies, prédictions et entraînements vers un fichier Excel."

    def add_arguments(self, parser):
        parser.add_argument("--code", type=str, default="BRENT_CRUDE_USD")
        parser.add_argument("--output", type=str, default=None)
        parser.add_argument("--limit", type=int, default=2000)

    def handle(self, *args, **options):
        code = options["code"]
        limit = options["limit"]
        output_path = options["output"] or str(settings.BASE_DIR / "export_oil_data.xlsx")

        wb = openpyxl.Workbook()

        self._write_prices_sheet(wb, code, limit)
        self._write_candles_sheet(wb, code, limit)
        self._write_predictions_sheet(wb, code, limit)
        self._write_training_sheet(wb)

        # Supprime la feuille par défaut vide créée par openpyxl
        if "Sheet" in wb.sheetnames:
            del wb["Sheet"]

        wb.save(output_path)
        self.stdout.write(self.style.SUCCESS(f"Export terminé: {output_path}"))

    def _style_header(self, ws, ncols):
        for col in range(1, ncols + 1):
            cell = ws.cell(row=1, column=col)
            cell.font = HEADER_FONT
            cell.fill = HEADER_FILL
            cell.alignment = Alignment(horizontal="center")

    def _autosize(self, ws, ncols, width=18):
        for col in range(1, ncols + 1):
            ws.column_dimensions[openpyxl.utils.get_column_letter(col)].width = width

    def _write_prices_sheet(self, wb, code, limit):
        ws = wb.active
        ws.title = "Prix bruts"
        headers = ["Date/Heure", "Prix (USD)", "Devise", "Source"]
        ws.append(headers)
        self._style_header(ws, len(headers))

        qs = OilPrice.objects.filter(code=code).order_by("-retrieved_at")[:limit]
        for p in reversed(qs):
            ws.append([
                p.retrieved_at.strftime("%Y-%m-%d %H:%M:%S"),
                float(p.price),
                p.currency,
                p.source,
            ])
            ws.cell(row=ws.max_row, column=2).number_format = "$#,##0.00"

        for row in ws.iter_rows(min_row=2):
            for cell in row:
                cell.font = BASE_FONT

        self._autosize(ws, len(headers))
        ws.freeze_panes = "A2"

    def _write_candles_sheet(self, wb, code, limit):
        ws = wb.create_sheet("Bougies OHLC")
        headers = ["Période", "Intervalle", "Open", "High", "Low", "Close"]
        ws.append(headers)
        self._style_header(ws, len(headers))

        qs = OilPriceCandle.objects.filter(code=code).order_by("-period_start")[:limit]
        candles = list(reversed(qs))
        for c in candles:
            ws.append([
                c.period_start.strftime("%Y-%m-%d %H:%M:%S"),
                c.interval,
                float(c.open), float(c.high), float(c.low), float(c.close),
            ])
            for col in (3, 4, 5, 6):
                ws.cell(row=ws.max_row, column=col).number_format = "$#,##0.00"

        for row in ws.iter_rows(min_row=2):
            for cell in row:
                cell.font = BASE_FONT

        self._autosize(ws, len(headers))
        ws.freeze_panes = "A2"

        # Graphique en ligne du Close (LibreOffice/Excel ne supporte pas nativement
        # les vrais chandeliers via openpyxl, donc on illustre avec le Close)
        if len(candles) > 1:
            chart = LineChart()
            chart.title = f"Évolution du prix de clôture — {code}"
            chart.y_axis.title = "USD"
            chart.x_axis.title = "Période"
            data = Reference(ws, min_col=6, min_row=1, max_row=ws.max_row)
            cats = Reference(ws, min_col=1, min_row=2, max_row=ws.max_row)
            chart.add_data(data, titles_from_data=True)
            chart.set_categories(cats)
            chart.width = 24
            chart.height = 12
            ws.add_chart(chart, f"H2")

    def _write_predictions_sheet(self, wb, code, limit):
        ws = wb.create_sheet("Prédictions")
        headers = ["Date prédiction", "Dernier prix connu", "Prix prédit", "Écart (%)"]
        ws.append(headers)
        self._style_header(ws, len(headers))

        qs = Prediction.objects.filter(code=code).order_by("-created_at")[:limit]
        for p in reversed(qs):
            last_price = float(p.last_known_price)
            predicted = float(p.predicted_price)
            change_pct = ((predicted - last_price) / last_price) * 100 if last_price else 0

            ws.append([
                p.created_at.strftime("%Y-%m-%d %H:%M:%S"),
                last_price,
                predicted,
                round(change_pct, 2),
            ])
            ws.cell(row=ws.max_row, column=2).number_format = "$#,##0.00"
            ws.cell(row=ws.max_row, column=3).number_format = "$#,##0.00"
            ws.cell(row=ws.max_row, column=4).number_format = "0.00%"
            ws.cell(row=ws.max_row, column=4).value = change_pct / 100

        for row in ws.iter_rows(min_row=2):
            for cell in row:
                cell.font = BASE_FONT

        self._autosize(ws, len(headers))
        ws.freeze_panes = "A2"

    def _write_training_sheet(self, wb):
        ws = wb.create_sheet("Entraînements")
        headers = [
            "Démarré le", "Statut", "Seq length", "Epochs", "Batch size",
            "Échantillons train", "Val loss", "Val MAE", "Message erreur",
        ]
        ws.append(headers)
        self._style_header(ws, len(headers))

        qs = TrainingRun.objects.all().order_by("-started_at")[:200]
        for r in qs:
            ws.append([
                r.started_at.strftime("%Y-%m-%d %H:%M:%S"),
                r.status,
                r.seq_length,
                r.epochs,
                r.batch_size,
                r.train_samples or "",
                float(r.val_loss) if r.val_loss else "",
                float(r.val_mae) if r.val_mae else "",
                r.error_message or "",
            ])

        for row in ws.iter_rows(min_row=2):
            for cell in row:
                cell.font = BASE_FONT

        self._autosize(ws, len(headers), width=20)
        ws.freeze_panes = "A2"