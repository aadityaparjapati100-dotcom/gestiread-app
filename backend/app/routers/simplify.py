from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.services.payloads import simplify_payload

router = APIRouter(prefix="/api", tags=["text"])


class SimplifyIn(BaseModel):
    text: str = Field(..., min_length=1, max_length=20000)
    max_keywords: int = Field(25, ge=1, le=100)


@router.post("/simplify")
def simplify(body: SimplifyIn):
    return simplify_payload(body.text, body.max_keywords)
