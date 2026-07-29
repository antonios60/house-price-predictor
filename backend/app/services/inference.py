import joblib
import numpy as np
import pandas as pd

class ModelService:
    def __init__(self):
        self.model = None

    def load_model(self, path: str):
        self.model = joblib.load(path)

    def predict(self, df: pd.DataFrame) -> float:
        if not self.model:
            raise RuntimeError("Model is not loaded")
        pred_log = self.model.predict(df)[0]
        return float(np.expm1(pred_log))

model_service = ModelService()