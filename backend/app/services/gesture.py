"""Trainable hand-sign recogniser (numpy only - works on any Python version).

Input  : 63 numbers = 21 MediaPipe hand landmarks x (x, y, z), exactly what the web page already extracts.
Method : normalise (wrist at origin, palm size = 1) -> k-nearest-neighbours with distance weighting.
Why    : with ~100 samples per sign it trains instantly and works well for static hand shapes
         (letters, numbers, simple words). You record the ISL signs yourself, so the signs are ISL.
Limits : static hand shapes only (no motion), one hand (the first detected).
"""
import json
import threading
from typing import Dict, List, Optional

import numpy as np

from app import config

K = 5
MIN_CONFIDENCE = 0.6
DIST_FLOOR = 0.9            # accept matches closer than this (normalised units) at minimum
_lock = threading.Lock()
_model = None               # cached {"X": ndarray, "y": list[str], "cutoff": float}

SAMPLES_FILE = lambda: config.DATA_DIR / "gesture_samples.json"
MODEL_FILE = lambda: config.DATA_DIR / "gesture_model.npz"
LABELS_FILE = lambda: config.DATA_DIR / "gesture_labels.json"


class GestureError(Exception):
    pass


class NotTrained(GestureError):
    pass


def normalize(features) -> np.ndarray:
    a = np.asarray(features, dtype=np.float64)
    if a.size != 63:
        raise GestureError("features must contain 63 numbers (21 landmarks x 3)")
    a = a.reshape(21, 3)
    a = a - a[0]                                   # wrist -> origin
    scale = float(np.linalg.norm(a[9, :2]))         # wrist -> middle-finger knuckle
    if scale < 1e-6:
        scale = float(np.abs(a[:, :2]).max()) or 1.0
    return (a / scale).reshape(-1)


def _mirror(v: np.ndarray) -> np.ndarray:
    m = v.reshape(21, 3).copy()
    m[:, 0] *= -1                                  # left hand <-> right hand
    return m.reshape(-1)


# ---------------------------------------------------------------- samples
def _load_samples() -> Dict[str, List[List[float]]]:
    f = SAMPLES_FILE()
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8"))
    return {}


def _save_samples(d):
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    SAMPLES_FILE().write_text(json.dumps(d), encoding="utf-8")


def add_samples(samples: List[dict], replace_labels: bool = True) -> dict:
    """samples: [{label, features[63]}].  A new recording of a label replaces its older samples."""
    with _lock:
        data = _load_samples()
        by_label: Dict[str, list] = {}
        for s in samples:
            label = str(s.get("label", "")).strip()
            feats = s.get("features")
            if not label or not feats or len(feats) != 63:
                continue
            by_label.setdefault(label, []).append([float(x) for x in feats])
        if not by_label:
            raise GestureError("No valid samples (need label + 63 features each)")
        for label, rows in by_label.items():
            data[label] = rows if replace_labels else data.get(label, []) + rows
        _save_samples(data)
    return status()


# ---------------------------------------------------------------- training
def train() -> dict:
    global _model
    with _lock:
        data = _load_samples()
        labels = [l for l, rows in data.items() if len(rows) >= 5]
        if len(labels) < 2:
            raise GestureError("Record at least 2 different signs (5+ samples each) before training")
        X, y = [], []
        for l in labels:
            for row in data[l]:
                v = normalize(row)
                X += [v, _mirror(v)]               # mirrored copy so either hand works
                y += [l, l]
        X = np.stack(X)
        # accuracy estimate: hold out every 5th ORIGINAL sample (never its own mirror) per label
        correct = total = 0
        for l in labels:
            idx = [i for i, lab in enumerate(y) if lab == l]
            originals = idx[0::2]
            held = set(originals[-max(1, len(originals) // 5):])   # last 20% of the recording (less leakage than random frames)
            held_idx = set()
            for h in held:
                held_idx.update({h, h + 1})        # drop the sample and its mirror from training
            train_mask = np.ones(len(y), bool)
            train_mask[list(held_idx)] = False
            for h in held:
                pred = _knn(X[train_mask], [y[i] for i in np.where(train_mask)[0]], X[h])[0]
                correct += int(pred == l)
                total += 1
        accuracy = correct / total if total else None
        # distance cutoff: how far from the training set a pose may be and still count as a sign
        centroid_d = []
        for l in labels:
            pts = np.stack([normalize(r) for r in data[l]])
            centroid_d.append(np.linalg.norm(pts - pts.mean(0), axis=1).mean())
        cutoff = max(DIST_FLOOR, 4.0 * float(np.mean(centroid_d)))
        config.DATA_DIR.mkdir(parents=True, exist_ok=True)
        np.savez(MODEL_FILE(), X=X, y=np.array(y), cutoff=cutoff)
        LABELS_FILE().write_text(json.dumps(labels), encoding="utf-8")
        _model = {"X": X, "y": y, "cutoff": cutoff}
    return {"trained": True, "labels": labels,
            "samples": {l: len(data[l]) for l in labels},
            "holdout_accuracy": accuracy, "holdout_tested": total}


def _load_model():
    global _model
    if _model is None:
        f = MODEL_FILE()
        if not f.exists():
            raise NotTrained("Gesture model not trained yet")
        z = np.load(f, allow_pickle=False)
        _model = {"X": z["X"], "y": [str(v) for v in z["y"]], "cutoff": float(z["cutoff"])}
    return _model


def _knn(X, y, q, k=K):
    d = np.linalg.norm(X - q, axis=1)
    order = np.argsort(d)[:k]
    w = 1.0 / (d[order] + 1e-6)
    votes: Dict[str, float] = {}
    for i, wi in zip(order, w):
        votes[y[i]] = votes.get(y[i], 0.0) + wi
    best = max(votes, key=votes.get)
    return best, votes[best] / sum(votes.values()), float(d[order[0]])


def predict(features) -> dict:
    m = _load_model()
    label, conf, dist = _knn(m["X"], m["y"], normalize(features))
    return {
        "status": "ok",
        "prediction": label,
        "confidence": float(round(conf, 3)),
        "distance": round(dist, 3),
        "recognized": bool(conf >= MIN_CONFIDENCE and dist <= m["cutoff"]),
    }


# ---------------------------------------------------------------- status / reset
def status() -> dict:
    data = _load_samples()
    trained = MODEL_FILE().exists()
    labels = []
    if trained and LABELS_FILE().exists():
        labels = json.loads(LABELS_FILE().read_text(encoding="utf-8"))
    return {"trained": trained, "labels": labels, "samples": {l: len(r) for l, r in data.items()}}


def reset(what: str = "all") -> dict:
    global _model
    with _lock:
        _model = None
        for f in (MODEL_FILE(), LABELS_FILE()):
            if f.exists():
                f.unlink()
        if what == "all" and SAMPLES_FILE().exists():
            SAMPLES_FILE().unlink()
    return status()
