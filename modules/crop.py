from pathlib import Path
import joblib
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = ROOT / "models" / "crop_model.joblib"
FEATURES = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]


def predict_crop(values: dict):
    missing = [name for name in FEATURES if name not in values]
    if missing:
        raise ValueError("Missing crop inputs: " + ", ".join(missing))
    if not MODEL_PATH.exists():
        raise FileNotFoundError("The crop recommendation model is missing from the models folder.")
    model = joblib.load(MODEL_PATH)
    row = pd.DataFrame([[float(values[name]) for name in FEATURES]], columns=FEATURES)
    prediction = str(model.predict(row)[0])
    probabilities = model.predict_proba(row)[0] if hasattr(model, "predict_proba") else None
    confidence = float(max(probabilities)) if probabilities is not None else None
    return prediction, confidence
