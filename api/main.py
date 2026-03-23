from fastapi import FastAPI

app = FastAPI(title = "F1 Strategy Predictor API", version = "1.0")

@app.get("/")
def read_root():
    return {"message": "Welcome to the F1 Strategy Predictor API!"}

@app.get("/api/strategy/{driver_id}")
def get_pit_stop_strategy(driver_id: int):
    dummy_prediction = {
        "driver_id": driver_id,
        "recommendation": "BOX NOW",
        "reason": "Tire degradation critical"
        "confidence: 87%"
        }
    return dummy_prediction