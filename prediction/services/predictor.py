import pickle

import numpy as np
from tensorflow.keras.models import load_model

from market.models import OilPrice
from prediction.models import Prediction
from training.models import TrainingRun


class PredictionError(Exception):
    pass


class OilPricePredictor:
    """Charge le dernier modèle entraîné avec succès et génère une prédiction."""

    def __init__(self, code: str = "BRENT_CRUDE_USD"):
        self.code = code
        self.training_run = self._get_latest_successful_run()
        self.model = load_model(self.training_run.model_path)
        with open(self.training_run.scaler_path, "rb") as f:
            self.scaler = pickle.load(f)

    def _get_latest_successful_run(self) -> TrainingRun:
        run = TrainingRun.objects.filter(status="success").order_by("-finished_at").first()
        if run is None:
            raise PredictionError(
                "Aucun entraînement réussi trouvé. Lance 'train_model' d'abord."
            )
        return run

    def _get_last_sequence(self) -> tuple[np.ndarray, OilPrice]:
        seq_length = self.training_run.seq_length
        queryset = OilPrice.objects.filter(code=self.code).order_by("-fetched_at")[:seq_length]
        records = list(reversed(queryset))

        if len(records) < seq_length:
            raise PredictionError(
                f"Pas assez de données récentes ({len(records)}/{seq_length}) "
                f"pour générer une prédiction."
            )

        prices = np.array([float(r.price) for r in records])
        return prices, records[-1]

    def predict_next(self) -> Prediction:
        prices, last_record = self._get_last_sequence()

        scaled = self.scaler.transform(prices.reshape(-1, 1)).flatten()
        X = scaled.reshape((1, len(scaled), 1))

        scaled_prediction = self.model.predict(X, verbose=0)
        predicted_price = self.scaler.inverse_transform(scaled_prediction)[0][0]

        prediction = Prediction.objects.create(
            training_run=self.training_run,
            code=self.code,
            last_known_price=last_record.price,
            last_known_at=last_record.fetched_at,
            predicted_price=round(float(predicted_price), 4),
        )
        return prediction