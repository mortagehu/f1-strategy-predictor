from fastapi import FastAPI, HTTPException
import pandas as pd
import joblib
import os

app = FastAPI(title="F1 Strategy Predictor API", version="1.0")

# Abszolút útvonalak a modellekhez (hogy a Docker és a lokális futtatás is megtalálja)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, 'ml_model', 'xgboost_f1_model.pkl')
COLUMNS_PATH = os.path.join(BASE_DIR, 'ml_model', 'model_columns.pkl')

# Modell betöltése a memóriába induláskor
try:
    model = joblib.load(MODEL_PATH)
    model_columns = joblib.load(COLUMNS_PATH)
    print("✅ XGBoost modell és oszlopok sikeresen betöltve!")
except Exception as e:
    print(f"❌ Hiba a modell betöltésekor: {e}")
    model = None
    model_columns = None

@app.get("/")
def read_root():
    return {"status": "API is running", "model_loaded": model is not None}

@app.get("/api/predict")
def predict_lap_time(tire_age: int, compound: str):
    if model is None:
        raise HTTPException(status_code=500, detail="A modell nem lett betöltve a szerverre.")

    compound_upper = compound.upper()

    # 1. Létrehozunk egy üres adatsort csupa 0-val, pont olyan oszlopokkal, amit a modell vár
    input_data = pd.DataFrame(0, index=[0], columns=model_columns)

    # 2. Beállítjuk a gumi korát
    input_data['current_tire_age'] = tire_age

    # 3. Beállítjuk a gumi típusát (One-Hot Encoding manuálisan)
    # Ha "SOFT"-ot kérünk, akkor a "compound_SOFT" oszlopot 1-re állítjuk
    compound_col = f'compound_{compound_upper}'
    if compound_col in input_data.columns:
        input_data[compound_col] = 1
    elif compound_upper not in ['SOFT', 'MEDIUM', 'HARD', 'INTERMEDIATE', 'WET']:
        # Ha valami hülyeséget ír be a felhasználó (pl. "KOCKÁS")
        raise HTTPException(status_code=400, detail="Ismeretlen gumitípus!")

    # 4. Predikció! Ráküldjük a modellt
    prediction = model.predict(input_data)[0]

    return {
        "tire_age": tire_age,
        "compound": compound_upper,
        "predicted_lap_duration_seconds": round(float(prediction), 3)
    }