import pytest
import requests

BASE_URL = "http://localhost:8000/api/predict"

def test_predict_happy_path():
    response = requests.get(f"{BASE_URL}?tire_age=10&compound=MEDIUM")
    assert response.status_code == 200
    data = response.json()
    assert "predicted_lap_duration_seconds" in data
    assert type(data["predicted_lap_duration_seconds"]) == float
    assert data["predicted_lap_duration_seconds"] > 70.0 # Egy F1-es kör biztosan hosszabb 70 mp-nél

def test_predict_invalid_compound():
    response = requests.get(f"{BASE_URL}?tire_age=5&compound=WOOD")
    assert response.status_code in [422, 500]

def test_predict_zero_tire_age():
    response = requests.get(f"{BASE_URL}?tire_age=0&compound=SOFT")
    assert response.status_code == 200
    data = response.json()
    assert data["predicted_lap_duration_seconds"] > 0