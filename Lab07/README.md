# Lab 07 – Used Car Price Estimator (Pakistan)

Lab 06 multiple linear regression model → saved with joblib → FastAPI → HTML/CSS/JS website → deployed on Vercel.

**Student:** Afzal Ali Ahmed · 2024-SE-04
**Live URL:** https://car-price-estimator-three.vercel.app/
**API docs:** https://car-price-estimator-three.vercel.app/docs

## Pages
Home · Estimate · Popular cars · How it works · About

## Structure
```
app.py                entry point used by Vercel (imports the FastAPI app)
train_and_save.py     re-creates the Lab 06 model as one pipeline and saves it
saved-model/          model.joblib, metadata.json, input_schema.json, metrics.json
api/                  main.py (routes) · schemas.py (input checks) · service.py (loads model, predicts)
ui/                   HTML pages, styles.css, app.js, site.js
tests/test_api.py     good and bad request checks
data/                 pakistan_used_cars_clean.csv
```

## API routes
| Method | Path | Job |
|---|---|---|
| GET | `/options` | valid choices for the form |
| GET | `/health` | API + model ready? |
| POST | `/predict` | `{"model","year","km","fuel"}` → estimate in PKR, range, warning |

## Run locally
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python train_and_save.py
uvicorn api.main:app --reload
```
Then open `127.0.0.1:8000` in your browser (website) and `127.0.0.1:8000/docs` (API docs). These addresses only work on your own computer while the local server is running.

Tests: `pip install pytest httpx` then `python -m pytest`

## Deployment
Deployed on Vercel (free Hobby plan) from the `Lab07` folder of this GitHub repository.
The trained model (`saved-model/model.joblib`) is committed to the repo and loaded when the app starts.
Library versions in `requirements.txt` are pinned to the ones used for training.

## Model
Features: Age (2020 − year), KM_k (km / 1000), CNG (0/1), one-hot Model (Alto = baseline).
Test set (766 ads): MAE 1.24 lakh, RMSE 1.83 lakh, R² 0.90.
Limits: only 6 models, years 2005–2018, cash ads; a straight line can predict too low for very old or high-mileage cars.