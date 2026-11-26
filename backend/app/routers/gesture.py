from typing import List, Optional

from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from app.services import gesture

router = APIRouter(prefix="/api", tags=["gesture"])


class SampleIn(BaseModel):
    label: str = Field(..., min_length=1, max_length=60)
    features: List[float]


class SamplesIn(BaseModel):
    samples: List[SampleIn] = Field(..., max_length=5000)


class PredictIn(BaseModel):
    features: Optional[List[float]] = None


class ResetIn(BaseModel):
    what: str = "all"        # "model" keeps recorded samples, "all" deletes both


@router.get("/gesture/status")
def gesture_status():
    return gesture.status()


@router.post("/gesture/samples")
def gesture_add_samples(body: SamplesIn):
    try:
        return gesture.add_samples([s.model_dump() for s in body.samples])
    except gesture.GestureError as e:
        raise HTTPException(422, str(e))


@router.post("/gesture/train")
def gesture_train():
    try:
        return gesture.train()
    except gesture.GestureError as e:
        raise HTTPException(422, str(e))


@router.post("/gesture/reset")
def gesture_reset(body: ResetIn):
    return gesture.reset(body.what)


@router.post("/predict-gesture")
def predict_gesture(body: PredictIn):
    if not body.features:
        raise HTTPException(422, "features (63 numbers) required")
    try:
        return gesture.predict(body.features)
    except gesture.NotTrained:
        return JSONResponse(status_code=501, content={
            "status": "model_not_trained", "prediction": None, "recognized": False,
            "message": "Gesture model not trained yet. Record signs, then press Train."})
    except gesture.GestureError as e:
        raise HTTPException(422, str(e))
