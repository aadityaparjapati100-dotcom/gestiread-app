"""Response builders shared by the API routes (and by the tests)."""
from app.services import isl, library, ocr, signs
from app.services import text as textsvc


def simplify_payload(text: str, max_keywords: int = 25) -> dict:
    simple = textsvc.simplify(text)
    kws = textsvc.keywords(simple, max_keywords)
    return {
        "original": textsvc.clean(text),
        "simplified": simple,
        "keywords": kws,
        "signs": signs.build_sequence(kws),
        "sign_mode": "fingerspelling",
    }


def text_to_isl_payload(text: str) -> dict:
    gloss = isl.text_to_gloss(text)
    return {"text": text, "gloss": gloss, "items": library.build_items(gloss),
            "note": "Approximate ISL gloss - have a fluent ISL signer check it"}


def document_payload(data: bytes, filename: str = "", lang: str = "eng") -> dict:
    """OCR -> simplify -> ISL.  Raises ocr.OCRUnavailable / ocr.OCRError / ValueError('no text')."""
    text, method = ocr.extract_text(data, filename, lang)
    if not text.strip():
        raise ValueError("No text found in the document")
    payload = simplify_payload(text)
    isl_part = text_to_isl_payload(payload["simplified"])
    return {"ocr_method": method, **payload, "gloss": isl_part["gloss"], "items": isl_part["items"]}
