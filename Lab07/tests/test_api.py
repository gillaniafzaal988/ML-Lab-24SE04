from fastapi.testclient import TestClient
from api.main import app

client = TestClient(app)
GOOD = {"model": "Civic", "year": 2016, "km": 60000, "fuel": "Petrol"}


def test_health():
    r = client.get("/health")
    assert r.status_code == 200 and r.json()["status"] == "ok"


def test_options_lists_six_models():
    r = client.get("/options")
    assert r.status_code == 200 and len(r.json()["models"]) == 6


def test_predict_good_request():
    r = client.post("/predict", json=GOOD)
    assert r.status_code == 200
    body = r.json()
    assert body["currency"] == "PKR" and body["estimate_pkr"] > 0


def test_predict_unknown_model():
    r = client.post("/predict", json={**GOOD, "model": "Ferrari"})
    assert r.status_code == 422


def test_predict_bad_year_and_fuel():
    assert client.post("/predict", json={**GOOD, "year": 1990}).status_code == 422
    assert client.post("/predict", json={**GOOD, "fuel": "Diesel"}).status_code == 422


def test_all_pages_open():
    for path in ["/", "/estimate", "/cars", "/how-it-works", "/about"]:
        assert client.get(path).status_code == 200, path
