from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware

from app import config
from app.routers import gesture, isl, landmarks, ocr, pipeline, simplify, tts

app = FastAPI(title="GestiRead API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=config.EXTRA_ORIGINS,
    allow_origin_regex=config.LOCAL_ORIGIN_REGEX,
    allow_methods=["*"],
    allow_headers=["*"],
)

for r in (pipeline, ocr, simplify, tts, landmarks, gesture, isl):
    app.include_router(r.router)


# Serve the existing frontend from the same server so only ONE command is needed.
# Whitelist only - never expose backend/.env or the rest of the repo.
_PAGES = {"index.html", "translator.html", "style.css", "script.js"}


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(config.REPO_ROOT / "index.html")


@app.get("/{name}", include_in_schema=False)
def site_file(name: str):
    if name not in _PAGES:
        raise HTTPException(404, "Not found")
    return FileResponse(config.REPO_ROOT / name)
