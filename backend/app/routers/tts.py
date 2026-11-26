from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel, Field

from app.services import tts

router = APIRouter(prefix="/api", tags=["speech"])


class TTSIn(BaseModel):
    text: str = Field(..., min_length=1, max_length=5000)
    lang: str = Field("en", min_length=2, max_length=10)
    slow: bool = False


@router.post("/tts")
def text_to_speech(body: TTSIn):
    try:
        audio = tts.synthesize(body.text, body.lang, body.slow)
    except tts.TTSError as e:
        raise HTTPException(502, str(e))
    return Response(content=audio, media_type="audio/mpeg")
