from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.routers.common import read_upload
from app.services import ocr

router = APIRouter(prefix="/api", tags=["ocr"])


@router.post("/ocr")
async def run_ocr(file: UploadFile = File(...), lang: str = Form("eng")):
    data = await read_upload(file)
    try:
        text, method = ocr.extract_text(data, file.filename or "", lang)
    except ocr.OCRUnavailable as e:
        raise HTTPException(503, str(e))
    except ocr.OCRError as e:
        raise HTTPException(422, str(e))
    return {"text": text, "method": method, "chars": len(text)}
