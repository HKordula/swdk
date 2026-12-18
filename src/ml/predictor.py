from pathlib import Path
import joblib
import pandas as pd

from src.config import MODEL_PATH, PD_HIGH_THRESHOLD, PD_LOW_THRESHOLD
from src.ml.preprocessing import FEATURE_COLUMNS
from src.schemas import ApplicantInput, MLPrediction


def map_pd_to_risk_class(pd_default: float) -> str:
    if pd_default < PD_LOW_THRESHOLD:
        return "Good"
    if pd_default < PD_HIGH_THRESHOLD:
        return "Standard"
    return "Bad"


class CreditRiskPredictor:
    def __init__(self, model_path: Path = MODEL_PATH):
        self.model_path = Path(model_path)
        self._pipeline = None

    def load(self) -> None:
        if not self.model_path.exists():
            raise FileNotFoundError(
                f"Nie znaleziono modelu: {self.model_path}. "
            )
        self._pipeline = joblib.load(self.model_path)

    def predict(self, applicant: ApplicantInput) -> MLPrediction:
        if self._pipeline is None:
            self.load()

        row = pd.DataFrame([applicant.to_feature_dict()])[FEATURE_COLUMNS]
        probas = self._pipeline.predict_proba(row)[0]
        classes = list(self._pipeline.classes_)

        idx_default = classes.index(1)
        pd_default = round(float(probas[idx_default]), 4)
        prob_repay = round(1.0 - pd_default, 4)

        return MLPrediction(
            predicted_class=map_pd_to_risk_class(pd_default),
            pd_default=pd_default,
            prob_repay=prob_repay,
        )
