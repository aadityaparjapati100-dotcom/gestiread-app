from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from app.services import library
from app.services.payloads import text_to_isl_payload

router = APIRouter(prefix="/api", tags=["isl"])

MAX_CLIP_BYTES = 30 * 1024 * 1024


class TextIn(BaseModel):
    text: str = Field(..., min_length=1, max_length=5000)


@router.post("/text-to-isl")
def text_to_isl(body: TextIn):
    return text_to_isl_payload(body.text)


@router.get("/isl/library")
def isl_library():
    return {"clips": library.list_clips()}


@router.post("/isl/clip")
async def isl_save_clip(gloss: str = Form(...), file: UploadFile = File(...)):
    data = await file.read(MAX_CLIP_BYTES + 1)
    if not data:
        raise HTTPException(400, "Empty recording")
    if len(data) > MAX_CLIP_BYTES:
        raise HTTPException(413, "Clip too large (max 30 MB)")
    try:
        slug = library.save_clip(gloss, data, file.filename or "", file.content_type or "")
    except library.LibraryError as e:
        raise HTTPException(422, str(e))
    return {"saved": slug, "clips": library.list_clips()}


@router.get("/isl/clip/{slug}")
def isl_get_clip(slug: str):
    p = library.clip_path(slug)
    if not p:
        raise HTTPException(404, "No clip for that sign")
    return FileResponse(p, media_type=library.media_type(p))


@router.delete("/isl/clip/{slug}")
def isl_delete_clip(slug: str):
    try:
        ok = library.delete_clip(slug)
    except library.LibraryError as e:
        raise HTTPException(422, str(e))
    if not ok:
        raise HTTPException(404, "No clip for that sign")
    return {"deleted": slug, "clips": library.list_clips()}
