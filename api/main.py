from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware as CORSIMiddleware
import pandas as pd
import joblib
import os

app = FastAPI(title="F1 Strategy Predictor API", version="1.0")

app.add_middleware(
    CORSIMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, 'xgboost_f1_model.pkl')
COLUMNS_PATH = os.path.join(BASE_DIR, 'model_columns.pkl')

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

    
    input_data = pd.DataFrame(0, index=[0], columns=model_columns)

   
    input_data['current_tire_age'] = tire_age

   
    compound_col = f'compound_{compound_upper}'
    if compound_col in input_data.columns:
        input_data[compound_col] = 1
    elif compound_upper not in ['SOFT', 'MEDIUM', 'HARD', 'INTERMEDIATE', 'WET']:
       
        raise HTTPException(status_code=400, detail="Ismeretlen gumitípus!")

   
    prediction = model.predict(input_data)[0]

    return {
        "tire_age": tire_age,
        "compound": compound_upper,
        "predicted_lap_duration_seconds": round(float(prediction), 3)
    }