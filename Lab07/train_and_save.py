"""Lab 07 step 1: re-create the Lab 06 model as ONE pipeline and save it.

Run once:  python train_and_save.py
Creates:   saved-model/model.joblib, metadata.json, input_schema.json, metrics.json
"""
import json
import datetime as dt

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

DATA = "data/pakistan_used_cars_clean.csv"
OUT = "saved-model"
REFERENCE_YEAR = 2020  # the dataset's Age column = 2020 - Year

# ---- same filtering as Lab 06, Task 4 -------------------------------------
SIX = ["Mehran VXR", "Alto", "Cultus VXR", "City IVTEC",
       "Civic VTi Oriel Prosmatec", "Corolla GLI"]
df = pd.read_csv(DATA)
cars = df[(df["Model"].isin(SIX))
          & (df["Transaction Type"] == "Cash")
          & (df["Year"].between(2005, 2018))
          & (df["Fuel"].isin(["Petrol", "CNG"]))
          & (df["Price_lakh"].between(1, 40))
          & (df["KMs Driven"].between(1000, 300000))].copy()
cars["Model"] = cars["Model"].replace({"Civic VTi Oriel Prosmatec": "Civic"})
cars["KM_k"] = cars["KMs Driven"] / 1000
cars["CNG"] = (cars["Fuel"] == "CNG").astype(int)
print("rows used:", cars.shape)

FEATURES = ["Age", "KM_k", "CNG", "Model"]
X, y = cars[FEATURES], cars["Price_lakh"]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# ---- ONE pipeline = preparation + Linear Regression ------------------------
# Alto is the baseline (first alphabetically), exactly like drop_first=True in Lab 06.
prep = ColumnTransformer(
    [("model_onehot", OneHotEncoder(drop="first", handle_unknown="error"), ["Model"])],
    remainder="passthrough",
)
pipeline = Pipeline([("prep", prep), ("lr", LinearRegression())])
pipeline.fit(X_train, y_train)

pred = pipeline.predict(X_test)
metrics = {
    "test_rows": int(len(y_test)),
    "test_mae_lakh": round(float(mean_absolute_error(y_test, pred)), 3),
    "test_rmse_lakh": round(float(np.sqrt(mean_squared_error(y_test, pred))), 3),
    "test_r2": round(float(r2_score(y_test, pred)), 3),
}
print("metrics:", metrics)

# ---- save everything -------------------------------------------------------
import os
os.makedirs(OUT, exist_ok=True)
joblib.dump(pipeline, f"{OUT}/model.joblib")

stats = cars.groupby("Model").agg(
    ads=("Price_lakh", "size"),
    min_year=("Year", "min"), max_year=("Year", "max"),
    max_km=("KMs Driven", "max"),
    median_price_lakh=("Price_lakh", "median"),
).round(2).reset_index()

schema = {
    "fields": {
        "model": {"type": "choice", "choices": sorted(cars["Model"].unique().tolist())},
        "year": {"type": "int", "min": 2005, "max": 2018},
        "km": {"type": "int", "min": 1000, "max": 300000, "unit": "km"},
        "fuel": {"type": "choice", "choices": ["Petrol", "CNG"]},
    },
    "reference_year": REFERENCE_YEAR,
    "per_model": stats.to_dict(orient="records"),
}
json.dump(schema, open(f"{OUT}/input_schema.json", "w"), indent=2)
json.dump(metrics, open(f"{OUT}/metrics.json", "w"), indent=2)
json.dump({
    "name": "Pakistan used-car price model (Lab 06 multiple linear regression)",
    "saved_on": dt.date.today().isoformat(),
    "source_data": "pakistan_used_cars_clean.csv (OLX Pakistan)",
    "features": FEATURES,
    "target": "Price_lakh (1 lakh = Rs 100,000)",
    "training_rows": int(len(y_train)),
    "python_libs": {"scikit-learn": sklearn.__version__, "pandas": pd.__version__},
    "author": "Afzal Ali Ahmed, 2024-SE-04",
}, open(f"{OUT}/metadata.json", "w"), indent=2)
print("saved to", OUT)
