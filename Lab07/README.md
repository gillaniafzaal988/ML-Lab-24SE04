---
title: Car Price Estimator
emoji: 🚗
sdk: docker
app_port: 7860
---

# Lab 07 – Used Car Price Estimator (Pakistan)

Lab 06 multiple linear regression model → saved with joblib → FastAPI → HTML/CSS/JS form → deployed.

**Student:** Afzal Ali Ahmed · 2024-SE-04
**Live URL:** https://car-price-estimator-three.vercel.app/
**API docs:** `<live URL>/docs`

## Structure
```
train_and_save.py     re-creates the Lab 06 model as one pipeline and saves it
saved-model/          model.joblib, metadata.json, input_schema.json, metrics.json
api/                  main.py (routes) · schemas.py (input checks) · service.py (loads model, predicts)
ui/                   index.html · styles.css · app.js
tests/test_api.py     good and bad request checks
data/                 pakistan_used_cars_clean.csv
```

## Routes
| Method | Path | Job |
|---|---|---|
| GET | `/options` | valid choices for the form |
| GET | `/health` | API + model ready? |
| POST | `/predict` | `{"model","year","km","fuel"}` → estimate in PKR, range, warning |

## Run locally
```
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python train_and_save.py
uvicorn api.main:app --reload
```
Then open `127.0.0.1:8000` in your browser (website) and `127.0.0.1:8000/docs` (API docs). These addresses only work on your own computer while the local server is running.
Tests: `pytest`

## Model
Features: Age (2020 − year), KM_k (km / 1000), CNG (0/1), one-hot Model (Alto = baseline).
Test set (766 ads): MAE 1.24 lakh, RMSE 1.83 lakh, R² 0.90.
Limits: only 6 models, years 2005–2018, cash ads; a straight line can predict too low for very old/high-km cars.
