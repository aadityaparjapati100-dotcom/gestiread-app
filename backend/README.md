# GestiRead backend (FastAPI) - runs on Python 3.10 - 3.14

One server does everything: it serves the website **and** the API at http://localhost:8000.

## What works

| Endpoint | What it does | Status |
|---|---|---|
| `GET /api/health` | which parts are available | real |
| `POST /api/ocr` (multipart `file`) | text from image / PDF (Tesseract; PDFs use text layer, OCR fallback) | real |
| `POST /api/simplify` (`{"text": "..."}`) | simplified text + keywords + sign sequence | real (rule-based) |
| `POST /api/document-to-sign` (multipart `file`) | OCR -> simplify -> sign sequence (used by `translator.html`) | real |
| `POST /api/tts` (`{"text": "..."}`) | mp3 via gTTS (**needs internet**) | real |
| `POST /api/landmarks` (multipart image) | 63 hand-landmark features, same order as `AI/extract_data.py` | real but **optional** (needs mediapipe, Python <= 3.12) |
| `POST /api/predict-gesture` | HTTP 501 `{"status":"model_not_trained"}` | stub (no model yet) |
| `GET /api/signs`, `GET /api/signs/{a-z,0-9}/image` | dataset stills for sign playback | real |

Sign playback = fingerspelling with the ASL dataset images (no sign videos exist in the repo). Not ISL grammar. Speech-to-Sign is not built.
The live camera hand tracking runs in the browser (JavaScript) and does not need Python mediapipe.

## Setup in VS Code (Windows, once)

1. Install **Tesseract**: https://github.com/UB-Mannheim/tesseract/wiki (default options).
2. In VS Code: **File > Open Folder** > your `getsiread` folder. Install the **Python** extension if VS Code asks.
3. Open a terminal: **Terminal > New Terminal**, then run:
```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```
(If activation is blocked: `Set-ExecutionPolicy -Scope Process Bypass`, then activate again.)
4. If Tesseract is not found later, copy `backend\.env.example` to `backend\.env` and set
   `TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe`.
5. When VS Code asks / bottom-right: select the interpreter `backend\.venv`.

## Run (every time)

**Option A - press F5** in VS Code ("GestiRead (backend + website)"). 
**Option B - terminal:**
```powershell
cd backend
.venv\Scripts\Activate.ps1
python -m uvicorn app.main:app --port 8000
```
Then open **http://localhost:8000/translator.html** in Chrome. API docs: http://localhost:8000/docs

## Optional: backend hand landmarks (Python 3.9-3.12 only)
`pip install -r requirements-landmarks.txt` in a 3.12 virtual environment. On 3.13/3.14 skip it.

## Demo flow
1. Upload a photo/PDF of printed text -> simplified text + fingerspelling signs.
2. **Speak** -> gTTS audio (browser-voice fallback offline).
3. **Start Camera** -> live hand landmarks; Dataset Collector buttons work.

## Tests
```powershell
cd backend
python tests/test_services.py
```

## Troubleshooting
- Card says OCR NOT INSTALLED / HTTP 503 -> Tesseract missing; set `TESSERACT_CMD` in `backend\.env`.
- `pip install` error -> send me the red text.
- `/api/tts` 502 -> no internet.

## ISL / sign-recognition endpoints (added)
| Endpoint | What |
|---|---|
| `POST /api/text-to-isl` `{"text"}` | approximate ISL gloss + per-word items (recorded clip or placeholder letters) |
| `GET /api/isl/library`, `POST /api/isl/clip` (form: `gloss`, `file`), `GET /api/isl/clip/{word}`, `DELETE /api/isl/clip/{word}` | clip library (files in `backend/sign_library/`) |
| `POST /api/gesture/samples`, `POST /api/gesture/train`, `GET /api/gesture/status`, `POST /api/gesture/reset` | teach + train signs (data in `backend/data/`) |
| `POST /api/predict-gesture` `{"features":[63 numbers]}` | recognised sign (HTTP 501 `model_not_trained` until trained) |

Tesseract is auto-detected in the usual Windows install folders (override with `TESSERACT_CMD`).
Tests: `python tests/test_services.py` and `python tests/test_isl_gesture.py`.
