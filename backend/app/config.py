import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent          # backend/
REPO_ROOT = BASE_DIR.parent

# Load backend/.env if present (tiny parser, avoids an extra dependency)
_env = BASE_DIR / ".env"
if _env.exists():
    for line in _env.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())

DATASET_DIR = Path(os.getenv("ASL_DATASET_DIR") or REPO_ROOT / "AI" / "asl_dataset")
EXTRA_ORIGINS = [o.strip() for o in os.getenv("CORS_ORIGINS", "").split(",") if o.strip()]
# Any port on localhost / 127.0.0.1 (python -m http.server, Vite 5173, Live Server 5500, ...)
LOCAL_ORIGIN_REGEX = r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$"

def _find_tesseract():
    """Use TESSERACT_CMD if set, else look in the usual Windows install folders, else rely on PATH."""
    env = os.getenv("TESSERACT_CMD")
    if env:
        return env
    candidates = [
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        os.path.join(os.getenv("LOCALAPPDATA", ""), "Programs", "Tesseract-OCR", "tesseract.exe"),
    ]
    for c in candidates:
        if c and os.path.isfile(c):
            return c
    return None


TESSERACT_CMD = _find_tesseract()
DATA_DIR = BASE_DIR / "data"                 # trained gesture model + recorded samples
SIGN_LIB_DIR = BASE_DIR / "sign_library"     # ISL clips recorded in the browser
MAX_UPLOAD_BYTES = int(os.getenv("MAX_UPLOAD_MB", "10")) * 1024 * 1024
