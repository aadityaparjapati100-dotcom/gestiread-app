import io
from typing import Tuple

import pytesseract
from PIL import Image, ImageOps

from app import config

if config.TESSERACT_CMD:
    pytesseract.pytesseract.tesseract_cmd = config.TESSERACT_CMD


class OCRError(Exception):
    pass


class OCRUnavailable(OCRError):
    """Tesseract engine is not installed / not found."""


def _ocr_image(img: Image.Image, lang: str) -> str:
    img = ImageOps.exif_transpose(img).convert("L")
    if max(img.size) < 1200:                      # upscale small photos - helps accuracy
        scale = 1200 / max(img.size)
        img = img.resize((int(img.width * scale), int(img.height * scale)))
    try:
        return pytesseract.image_to_string(img, lang=lang)
    except pytesseract.TesseractNotFoundError as e:
        raise OCRUnavailable("Tesseract is not installed or not on PATH") from e
    except pytesseract.TesseractError as e:
        raise OCRError(f"Tesseract failed: {e}") from e


def extract_text(data: bytes, filename: str = "", lang: str = "eng") -> Tuple[str, str]:
    """Returns (text, method). Supports PNG/JPG/etc. and PDF (text layer first, OCR fallback)."""
    is_pdf = data[:5] == b"%PDF-" or filename.lower().endswith(".pdf")
    if is_pdf:
        try:
            import fitz  # PyMuPDF
        except ImportError as e:
            raise OCRError("PDF support needs PyMuPDF (pip install pymupdf)") from e
        try:
            doc = fitz.open(stream=data, filetype="pdf")
        except Exception as e:
            raise OCRError("Could not open PDF") from e
        texts, used_ocr = [], False
        for page in list(doc)[:5]:                 # cap pages for demo speed
            t = page.get_text().strip()
            if len(t) < 20:
                pix = page.get_pixmap(dpi=200)
                t = _ocr_image(Image.open(io.BytesIO(pix.tobytes("png"))), lang)
                used_ocr = True
            texts.append(t)
        return "\n".join(texts).strip(), ("pdf+ocr" if used_ocr else "pdf-text")
    try:
        img = Image.open(io.BytesIO(data))
        img.load()
    except Exception as e:
        raise OCRError("Unsupported or corrupt image file") from e
    return _ocr_image(img, lang).strip(), "ocr"
