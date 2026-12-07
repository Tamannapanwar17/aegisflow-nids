from fastapi import FastAPI
from pydantic import BaseModel
import joblib
import numpy as np
import keras
from preprocess import FEATURE_NAMES, CLASSES

app = FastAPI(title="AegisFlow Keras Transformer Inference API")
model = keras.models.load_model("nids_transformer.keras")
scaler = joblib.load("scaler.pkl")

class NetworkFlow(BaseModel):
    features: list[float]

@app.post("/predict")
async def predict_flow(flow: NetworkFlow):
    raw_input = np.array([flow.features], dtype="float32")
    scaled_input = scaler.transform(raw_input)

    probs, attn_scores = model.predict(scaled_input, verbose=0)
    pred_idx = int(np.argmax(probs[0]))
    confidence = float(probs[0][pred_idx])

    feature_importance = np.mean(attn_scores[0], axis=(0, 1))
    feature_importance = feature_importance / np.sum(feature_importance)

    attention_map = {
        FEATURE_NAMES[i]: round(float(feature_importance[i]), 4)
        for i in range(len(FEATURE_NAMES))
    }

    return {
        "attack_type": CLASSES[pred_idx],
        "confidence": round(confidence, 4),
        "attention_weights": attention_map,
    }
