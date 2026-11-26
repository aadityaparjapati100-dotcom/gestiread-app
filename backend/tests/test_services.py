"""Service-level checks (no web server needed).  Run from backend/:  python tests/test_services.py"""
import io, os, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# fake dataset so the signs service can be tested without the 59 MB real one
tmp = Path(tempfile.mkdtemp())
for t in "abcdefghijklmnopqrstuvwxyz0123456789":
    (tmp / t).mkdir()
    (tmp / t / f"{t}_1.jpeg").write_bytes(b"\xff\xd8fake")
os.environ["ASL_DATASET_DIR"] = str(tmp)

from app.services import ocr, signs, text  # noqa: E402

# --- text
s = text.simplify("In order to utilize this service, individuals must obtain approval; the form is required.")
assert "to use" in s and "people" in s and "get" in s, s
kw = text.keywords(s)
assert "the" not in kw and "use" in kw, kw
print("text ok:", s, kw)

# --- signs
assert len(signs.available_tokens()) == 36
assert signs.image_for("../etc") is None and signs.image_for("a")
seq = signs.build_sequence(["hi", "x1"])
assert [l["token"] for l in seq[0]["letters"]] == ["h", "i"], seq
print("signs ok")

# --- OCR (needs the tesseract binary)
from PIL import Image, ImageDraw, ImageFont
img = Image.new("RGB", (900, 200), "white")
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 56)
except OSError:
    font = ImageFont.load_default()
ImageDraw.Draw(img).text((20, 60), "Please take medicine", fill="black", font=font)
buf = io.BytesIO(); img.save(buf, "PNG")
out, method = ocr.extract_text(buf.getvalue(), "t.png")
assert "medicine" in out.lower(), out
print("ocr ok:", repr(out), method)

# error handling
try:
    ocr.extract_text(b"not an image", "x.png"); raise SystemExit("expected OCRError")
except ocr.OCRError:
    print("ocr bad-file handling ok")
print("ALL SERVICE TESTS PASSED")
