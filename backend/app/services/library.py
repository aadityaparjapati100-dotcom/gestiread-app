"""ISL clip library: one short video per word, recorded in the browser and saved on disk."""
import re
from pathlib import Path
from typing import List, Optional

from app import config
from app.services import signs

EXTS = {".webm": "video/webm", ".mp4": "video/mp4", ".ogv": "video/ogg", ".mov": "video/quicktime"}


class LibraryError(Exception):
    pass


def slugify(word: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", word.lower()).strip("-")[:40]
    if not s:
        raise LibraryError("Give the sign a name using letters or numbers")
    return s


def clip_path(slug: str) -> Optional[Path]:
    if not re.fullmatch(r"[a-z0-9-]{1,40}", slug):
        return None
    for ext in EXTS:
        p = config.SIGN_LIB_DIR / f"{slug}{ext}"
        if p.is_file():
            return p
    return None


def save_clip(word: str, data: bytes, filename: str = "", content_type: str = "") -> str:
    slug = slugify(word)
    ext = Path(filename or "").suffix.lower()
    if ext not in EXTS:
        ext = ".mp4" if "mp4" in (content_type or "") else ".webm"
    config.SIGN_LIB_DIR.mkdir(parents=True, exist_ok=True)
    for e in EXTS:                                   # replace any older clip of this word
        old = config.SIGN_LIB_DIR / f"{slug}{e}"
        if old.exists():
            old.unlink()
    (config.SIGN_LIB_DIR / f"{slug}{ext}").write_bytes(data)
    return slug


def delete_clip(word: str) -> bool:
    p = clip_path(slugify(word))
    if p:
        p.unlink()
        return True
    return False


def list_clips() -> List[str]:
    if not config.SIGN_LIB_DIR.is_dir():
        return []
    return sorted({p.stem for p in config.SIGN_LIB_DIR.iterdir() if p.suffix.lower() in EXTS})


def media_type(path: Path) -> str:
    return EXTS.get(path.suffix.lower(), "application/octet-stream")


def build_items(gloss: List[str]) -> List[dict]:
    """For each gloss word: the recorded ISL clip if there is one, else a visible fallback."""
    items = []
    for g in gloss:
        try:
            slug = slugify(g)
        except LibraryError:
            continue
        if clip_path(slug):
            items.append({"gloss": g, "type": "clip", "url": f"/api/isl/clip/{slug}"})
        else:
            items.append({"gloss": g, "type": "fingerspell", "letters": signs.spell(g),
                          "note": "No ISL clip recorded yet - showing ASL letters as a placeholder"})
    return items
