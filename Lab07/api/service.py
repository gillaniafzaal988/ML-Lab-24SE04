"""Opens the saved model once and turns car details into an estimate."""
import json
from pathlib import Path

import joblib
import pandas as pd

MODEL_DIR = Path(__file__).resolve().parent.parent / "saved-model"

# Loaded ONCE when the app starts (not for every request).
pipeline = joblib.load(MODEL_DIR / "model.joblib")
schema = json.loads((MODEL_DIR / "input_schema.json").read_text())
metrics = json.loads((MODEL_DIR / "metrics.json").read_text())
metadata = json.loads((MODEL_DIR / "metadata.json").read_text())

REFERENCE_YEAR = schema["reference_year"]
PER_MODEL = {row["Model"]: row for row in schema["per_model"]}
MODELS = schema["fields"]["model"]["choices"]
LAKH = 100_000
MAE = metrics["test_mae_lakh"]          # typical error on unseen cars, in lakh
MIN_PRICE_LAKH = 1.0                    # the model was trained on prices from 1 lakh


def get_options() -> dict:
    """Valid choices for the form."""
    return {
        "models": [
            {"name": m, "ads": PER_MODEL[m]["ads"],
             "min_year": PER_MODEL[m]["min_year"], "max_year": PER_MODEL[m]["max_year"],
             "median_price_lakh": PER_MODEL[m]["median_price_lakh"]}
            for m in MODELS
        ],
        "fuels": schema["fields"]["fuel"]["choices"],
        "year": schema["fields"]["year"],
        "km": schema["fields"]["km"],
        "metrics": metrics,
    }


def predict_price(model: str, year: int, km: int, fuel: str) -> dict:
    if model not in PER_MODEL:
        raise ValueError(f"Unknown model '{model}'. Choose one of: {', '.join(MODELS)}")

    row = pd.DataFrame([{
        "Age": REFERENCE_YEAR - year,      # same definition as in the dataset
        "KM_k": km / 1000,                 # km in thousands, as in Lab 06
        "CNG": 1 if fuel == "CNG" else 0,
        "Model": model,
    }])
    raw = float(pipeline.predict(row)[0])

    warnings = []
    info = PER_MODEL[model]
    if info["ads"] < 300:
        warnings.append(f"Only {info['ads']} ads were used for {model}, so treat this as a rough guide.")
    if not (info["min_year"] <= year <= info["max_year"]):
        warnings.append(f"Few {model} ads exist for {year}; the estimate may be unreliable.")
    if raw < MIN_PRICE_LAKH:
        warnings.append("A straight-line model gives an unrealistically low value for this "
                        "car (very old / high mileage); showing the lowest price it was trained on.")
        raw = MIN_PRICE_LAKH

    lakh = round(raw, 2)
    return {
        "estimate_lakh": lakh,
        "estimate_pkr": int(round(lakh * LAKH, -3)),
        "currency": "PKR",
        "range_pkr": {"low": int(max(MIN_PRICE_LAKH, lakh - MAE) * LAKH // 1000 * 1000),
                      "high": int((lakh + MAE) * LAKH // 1000 * 1000)},
        "warning": " ".join(warnings) or None,
    }
