"""FastAPI app: three routes (/options, /health, /predict) + serves the web page."""
import logging
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from . import service
from .schemas import CarRequest, PredictionResponse

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("car-price-api")

app = FastAPI(title="Pakistan Used-Car Price Estimator", version="1.0")

UI_DIR = Path(__file__).resolve().parent.parent / "ui"


@app.get("/health")
def health():
    """Is the API up and the model loaded?"""
    return {"status": "ok", "model": service.metadata["name"], "saved_on": service.metadata["saved_on"]}


@app.get("/options")
def options():
    """Valid choices so the form never offers something the model can't use."""
    return service.get_options()


@app.post("/predict", response_model=PredictionResponse)
def predict(car: CarRequest):
    try:
        result = service.predict_price(car.model, car.year, car.km, car.fuel)
    except ValueError as e:                       # bad detail -> tell the person what to fix
        raise HTTPException(status_code=422, detail=str(e))
    except Exception:                              # technical failure -> log for the team
        log.exception("prediction failed")
        raise HTTPException(status_code=500, detail="Something went wrong. Please try again.")
    log.info("predicted %s %s %s km %s -> %s lakh", car.model, car.year, car.km, car.fuel, result["estimate_lakh"])
    return result


# ---- the website: one URL, several pages, same server (no CORS problems) ----
app.mount("/static", StaticFiles(directory=UI_DIR), name="static")

PAGES = {"/": "index.html", "/estimate": "estimate.html", "/cars": "cars.html",
         "/how-it-works": "how-it-works.html", "/about": "about.html"}


def _make_page(filename: str):
    def page():
        return FileResponse(UI_DIR / filename)
    return page


for _path, _file in PAGES.items():
    app.add_api_route(_path, _make_page(_file), methods=["GET"], include_in_schema=False)
