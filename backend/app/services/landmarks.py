"""Hand landmark extraction - same feature layout as AI/extract_data.py:
[x0, y0, z0, x1, y1, z1, ... x20, y20, z20]  (21 joints x 3 = 63 values)."""
import threading
from typing import Optional

COLUMNS = [f"{a}{i}" for i in range(21) for a in "xyz"]
_lock = threading.Lock()
_hands = None


class LandmarkError(Exception):
    pass


class LandmarkUnavailable(LandmarkError):
    pass


def _get_hands():
    global _hands
    if _hands is None:
        try:
            import mediapipe as mp
            _hands = mp.solutions.hands.Hands(
                static_image_mode=True, max_num_hands=1, min_detection_confidence=0.5
            )
        except AttributeError as e:
            raise LandmarkUnavailable(
                "This mediapipe version has no `solutions` API. Install mediapipe==0.10.14 (Python 3.9-3.12)."
            ) from e
        except ImportError as e:
            raise LandmarkUnavailable(
                "mediapipe is not installed (optional; needs Python 3.9-3.12: pip install -r requirements-landmarks.txt)"
            ) from e
    return _hands


def available() -> bool:
    try:
        _get_hands()
        return True
    except LandmarkUnavailable:
        return False


def extract(image_bytes: bytes) -> Optional[list]:
    """Returns 63 floats, or None if no hand was detected."""
    try:
        import cv2
        import numpy as np
    except ImportError as e:
        raise LandmarkUnavailable("Landmark extraction needs opencv + numpy (pip install -r requirements-landmarks.txt, Python 3.9-3.12)") from e
    arr = np.frombuffer(image_bytes, dtype=np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if img is None:
        raise LandmarkError("Could not decode image")
    rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    hands = _get_hands()
    with _lock:                                    # mediapipe Hands is not thread-safe
        res = hands.process(rgb)
    if not res.multi_hand_landmarks:
        return None
    feats = []
    for lm in res.multi_hand_landmarks[0].landmark:
        feats += [lm.x, lm.y, lm.z]
    return feats
