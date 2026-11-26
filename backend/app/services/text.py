"""Rule-based text simplification + keyword extraction (no ML model needed)."""
import re
from typing import List

STOPWORDS = set("""
a an the and or but if then else of at by for with about against between into through during before after
above below to from up down in out on off over under again further once here there when where why how all any
both each few more most other some such no nor not only own same so than too very can will just don should now
is are was were be been being am do does did doing have has had having i me my myself we our ours you your yours
he him his she her hers it its they them their theirs what which who whom this that these those would could shall
may might must also however moreover therefore thus hence per via etc
""".split())

# Long/formal phrase -> plain phrase
PHRASES = {
    "in order to": "to", "due to the fact that": "because", "in the event that": "if",
    "prior to": "before", "subsequent to": "after", "with regard to": "about",
    "with respect to": "about", "a number of": "some", "at this point in time": "now",
    "utilize": "use", "utilise": "use", "commence": "start", "terminate": "end",
    "purchase": "buy", "assist": "help", "approximately": "about", "require": "need",
    "requirements": "needs", "additional": "more", "obtain": "get", "provide": "give",
    "demonstrate": "show", "sufficient": "enough", "individuals": "people",
    "individual": "person", "attempt": "try", "regarding": "about",
}


def clean(text: str) -> str:
    text = text.replace("\r", "\n")
    text = re.sub(r"-\n(?=\w)", "", text)          # re-join hyphenated line breaks
    text = re.sub(r"\s*\n\s*", " ", text)
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()


def simplify(text: str) -> str:
    out = clean(text).lower()
    for long, short in sorted(PHRASES.items(), key=lambda kv: -len(kv[0])):
        out = re.sub(rf"\b{re.escape(long)}\b", short, out)
    # shorten very long sentences at commas / semicolons
    sentences = re.split(r"(?<=[.!?])\s+", out)
    result = []
    for s in sentences:
        parts = [p.strip() for p in re.split(r"[;,]", s) if p.strip()] if len(s.split()) > 18 else [s]
        result.extend(p.rstrip(".") + "." for p in parts if p)
    return " ".join(result).strip()


def keywords(text: str, limit: int = 25) -> List[str]:
    words = re.findall(r"[a-z0-9]+(?:'[a-z]+)?", text.lower())
    seen, out = set(), []
    for w in words:
        if w in STOPWORDS or len(w) < 2 and not w.isdigit():
            continue
        if w not in seen:
            seen.add(w)
            out.append(w)
        if len(out) >= limit:
            break
    return out
