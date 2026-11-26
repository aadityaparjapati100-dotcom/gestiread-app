"""Gesture recogniser + ISL gloss + clip library checks (no web server).  Run: python tests/test_isl_gesture.py"""
import sys, tempfile
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app import config
tmp = Path(tempfile.mkdtemp())
config.DATA_DIR = tmp / "data"
config.SIGN_LIB_DIR = tmp / "lib"

from app.services import gesture, isl, library

rng = np.random.default_rng(0)


def template():
    a = rng.normal(0, 0.12, (21, 3)); a[0] = 0; a[9] = [0, -0.2, 0]
    return a


def frame(t, sigma=0.01):
    a = t + rng.normal(0, sigma, t.shape)
    a = a * rng.uniform(0.85, 1.15) + np.array([rng.uniform(0.2, 0.6), rng.uniform(0.4, 0.8), 0])
    return a.reshape(-1).tolist()


templates = {w: template() for w in ["hello", "thanks", "water", "help"]}

# not trained -> NotTrained
try:
    gesture.predict(frame(templates["hello"])); raise SystemExit("expected NotTrained")
except gesture.NotTrained:
    print("untrained -> NotTrained ok")

for w, t in templates.items():
    gesture.add_samples([{"label": w, "features": frame(t)} for _ in range(100)])
res = gesture.train()
print("train:", res["labels"], "holdout acc", res["holdout_accuracy"])
assert res["holdout_accuracy"] >= 0.95

hits = 0
for w, t in templates.items():
    for _ in range(25):
        p = gesture.predict(frame(t, 0.015)); hits += p["prediction"] == w and p["recognized"]
print("live-like accuracy:", hits / 100)
assert hits >= 90

# mirrored (other hand) still recognised
t = templates["water"].copy(); t[:, 0] *= -1
p = gesture.predict(frame(t)); print("mirrored:", p); assert p["prediction"] == "water"

# a pose that was never recorded should usually be rejected
rej = sum(not gesture.predict(frame(template()))["recognized"] for _ in range(50))
print("unknown poses rejected: %d/50" % rej); assert rej >= 40

# persistence: drop cache, reload from disk
gesture._model = None
assert gesture.predict(frame(templates["help"]))["prediction"] == "help"
assert gesture.status()["trained"] and set(gesture.status()["labels"]) == set(templates)
gesture.reset("all"); assert not gesture.status()["trained"]
print("persistence/reset ok")

# bad input
for bad in ([1, 2, 3],):
    try: gesture.normalize(bad); raise SystemExit("expected error")
    except gesture.GestureError: pass

# ISL gloss
cases = {
    "I am going to the market tomorrow.": "TOMORROW I MARKET GO",
    "What is your name?": "YOUR NAME WHAT",
    "She doesn't like tea": "SHE TEA LIKE NOT",
    "Where do you live?": "YOU LIVE WHERE",
}
for k, v in cases.items():
    got = " ".join(isl.text_to_gloss(k)); assert got == v, (k, got)
print("gloss ok")

# clip library
assert library.slugify("Thank You!") == "thank-you"
library.save_clip("Market", b"webmdata", "x.webm", "video/webm")
assert library.list_clips() == ["market"]
items = library.build_items(["TOMORROW", "MARKET"])
assert items[1]["type"] == "clip" and items[1]["url"] == "/api/isl/clip/market" and items[0]["type"] == "fingerspell"
assert library.clip_path("../x") is None
library.save_clip("market", b"mp4data", "x.mp4", "video/mp4"); assert library.clip_path("market").suffix == ".mp4"
assert library.delete_clip("market") and library.list_clips() == []
print("library ok")
print("ALL ISL/GESTURE TESTS PASSED")
