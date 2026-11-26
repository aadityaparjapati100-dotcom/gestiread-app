from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse

from app.routers.common import read_upload
from app.services import gesture, landmarks, library, ocr, signs
from app.services.payloads import document_payload

router = APIRouter(prefix="/api", tags=["pipeline"])


@router.get("/health")
def health():
    import shutil
    from app import config
    tess = bool(shutil.which(config.TESSERACT_CMD or "tesseract"))
    try:
        import gtts  # noqa: F401
        gtts_ok = True
    except ImportError:
        gtts_ok = False
    return {
        "status": "ok",
        "ocr": tess,
        "tts": gtts_ok,
        "landmarks": landmarks.available(),
        "gesture_model": "trained" if gesture.status()["trained"] else "not_trained",
        "isl_clips": len(library.list_clips()),
        "sign_tokens": len(signs.available_tokens()),
    }


@router.post("/document-to-sign")
async def document_to_sign(file: UploadFile = File(...), lang: str = Form("eng")):
    data = await read_upload(file)
    try:
        return document_payload(data, file.filename or "", lang)
    except ocr.OCRUnavailable as e:
        raise HTTPException(503, str(e))
    except ocr.OCRError as e:
        raise HTTPException(422, str(e))
    except ValueError as e:
        raise HTTPException(422, str(e))


@router.get("/signs")
def list_signs():
    return {"tokens": signs.available_tokens(), "mode": "fingerspelling"}


@router.get("/signs/{token}/image")
def sign_image(token: str):
    p = signs.image_for(token)
    if not p:
        raise HTTPException(404, "No image for that token")
    return FileResponse(p)
