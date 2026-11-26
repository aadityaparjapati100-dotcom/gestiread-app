from fastapi import APIRouter, File, HTTPException, UploadFile

from app.routers.common import read_upload
from app.services import landmarks

router = APIRouter(prefix="/api", tags=["landmarks"])


@router.post("/landmarks")
async def extract_landmarks(file: UploadFile = File(...)):
    data = await read_upload(file)
    try:
        feats = landmarks.extract(data)
    except landmarks.LandmarkUnavailable as e:
        raise HTTPException(503, str(e))
    except landmarks.LandmarkError as e:
        raise HTTPException(422, str(e))
    if feats is None:
        return {"detected": False, "features": None, "columns": landmarks.COLUMNS}
    return {"detected": True, "features": feats, "columns": landmarks.COLUMNS}
