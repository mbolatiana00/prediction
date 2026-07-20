import os
import pickle
from datetime import datetime, timezone

import numpy as np
from django.conf import settings
from django.core.management.base import BaseCommand
from tensorflow.keras.callbacks import EarlyStopping

from market.models import OilPrice
from training.models import TrainingRun
from training.ml.preprocessing import prepare_training_data
from training.ml.model import build_lstm_model


MODELS_DIR = settings.BASE_DIR / "training" / "models_saved"


class Command(BaseCommand):
    help = "Entraîne le modèle LSTM sur les prix du pétrole stockés en base."

    def add_arguments(self, parser):
        parser.add_argument("--code", type=str, default="BRENT_CRUDE_USD")

    def handle(self, *args, **options):
        code = options["code"]
        seq_length = settings.SEQ_LENGTH
        epochs = settings.EPOCHS
        batch_size = settings.BATCH_SIZE

        run = TrainingRun.objects.create(
            seq_length=seq_length, epochs=epochs, batch_size=batch_size
        )

        try:
            queryset = OilPrice.objects.filter(code=code).order_by("fetched_at")
            prices = np.array([float(p.price) for p in queryset])

            min_required = seq_length + 10
            if len(prices) < min_required:
                raise ValueError(
                    f"Pas assez de données ({len(prices)}). "
                    f"Il en faut au moins {min_required} pour seq_length={seq_length}. "
                    f"Lance 'fetch_oil_prices' plusieurs fois (idéalement via cron) pour accumuler l'historique."
                )

            X_train, y_train, X_val, y_val, scaler = prepare_training_data(
                prices, seq_length
            )

            model = build_lstm_model(seq_length)

            early_stop = EarlyStopping(
                monitor="val_loss", patience=10, restore_best_weights=True
            )

            history = model.fit(
                X_train, y_train,
                validation_data=(X_val, y_val),
                epochs=epochs,
                batch_size=batch_size,
                callbacks=[early_stop],
                verbose=1,
            )

            MODELS_DIR.mkdir(parents=True, exist_ok=True)
            timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
            model_path = MODELS_DIR / f"lstm_{code}_{timestamp}.keras"
            scaler_path = MODELS_DIR / f"scaler_{code}_{timestamp}.pkl"

            model.save(model_path)
            with open(scaler_path, "wb") as f:
                pickle.dump(scaler, f)

            val_loss = float(history.history["val_loss"][-1])
            val_mae = float(history.history["val_mae"][-1])

            run.status = "success"
            run.finished_at = datetime.now(timezone.utc)
            run.train_samples = len(X_train)
            run.val_loss = val_loss
            run.val_mae = val_mae
            run.model_path = str(model_path)
            run.scaler_path = str(scaler_path)
            run.save()

            self.stdout.write(self.style.SUCCESS(
                f"Entraînement terminé. val_loss={val_loss:.5f} val_mae={val_mae:.5f}\n"
                f"Modèle sauvegardé: {model_path}"
            ))

        except Exception as exc:
            run.status = "failed"
            run.finished_at = datetime.now(timezone.utc)
            run.error_message = str(exc)
            run.save()
            self.stderr.write(self.style.ERROR(f"Échec de l'entraînement: {exc}"))