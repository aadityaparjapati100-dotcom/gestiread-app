"""Fingerspelling 'sign clips' built from the ASL dataset images (A-Z, 0-9).

There are no sign videos in the repo, so word -> sign is done by spelling the word
letter by letter with the dataset stills. This is fingerspelling, not ISL grammar.
"""
import re
from pathlib import Path
from typing import List, Optional

from app import config

_IMG_EXT = {".jpeg", ".jpg", ".png"}


def available_tokens() -> List[str]:
    d = config.DATASET_DIR
    if not d.is_dir():
        return []
    return sorted(p.name.lower() for p in d.iterdir() if p.is_dir() and len(p.name) == 1)


def image_for(token: str) -> Optional[Path]:
    token = token.lower()
    if not re.fullmatch(r"[a-z0-9]", token):          # also blocks path traversal
        return None
    folder = config.DATASET_DIR / token
    if not folder.is_dir():
        return None
    files = sorted(f for f in folder.iterdir() if f.is_file() and f.suffix.lower() in _IMG_EXT)
    return files[0] if files else None


def spell(word: str) -> List[dict]:
    """word -> [{token, url}] for each letter/digit that has an image."""
    out = []
    for ch in word.lower():
        if re.fullmatch(r"[a-z0-9]", ch) and image_for(ch):
            out.append({"token": ch, "url": f"/api/signs/{ch}/image"})
    return out


def build_sequence(words: List[str]) -> List[dict]:
    return [{"word": w, "letters": spell(w)} for w in words]
