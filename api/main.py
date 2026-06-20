# Di bagian ini merupakan FastAPI sederhana untuk deployment model Random Forest.
# API ini bukan sumber data eksternal dari final project. Tujuannya hanya membungkus model agar bisa 
# menerima input dan mengembalikan prediksi longevity lagu.

from __future__ import annotations

from pathlib import Path

import joblib
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = ROOT / "models" / "longevity_model.pkl"

app = FastAPI(
    title="KPOP vs Indonesian Pop Longevity Prediction API",
    description="API prediksi jangka ketahanan lagu di Spotify Indonesia Daily Chart.",
)

model = joblib.load(MODEL_PATH)

class SongFeatures(BaseModel):
    Genre_Group: str = Field(..., example="KPOP")
    Industry_Label: str = Field(..., example="KPOP")
    Music_Genre: str = Field(..., example="R&B Pop")
    Mood_Class: str = Field(..., example="Tenang/Calm")
    T10: int = Field(..., example=120)
    Peak_Rank: int = Field(..., example=1)
    Peak_Count: int = Field(..., example=10)
    PkStreams: int = Field(..., example=500000)
    Total: int = Field(..., example=50000000)

@app.get("/")
def home():
    return {
        "status": "API aktif",
        "message": "Gunakan POST /predict untuk prediksi longevity lagu.",
    }

@app.post("/predict")
def predict(features: SongFeatures):
    data = pd.DataFrame([features.model_dump()])
    prediction = model.predict(data)[0]

    result = {"prediction": str(prediction)}

    if hasattr(model, "predict_proba"):
        probabilities = model.predict_proba(data)[0]
        result["probabilities"] = {
            str(label): round(float(prob), 4)
            for label, prob in zip(model.classes_, probabilities)
        }

    return result
