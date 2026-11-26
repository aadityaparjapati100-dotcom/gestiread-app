"""English text -> approximate ISL gloss (rule-based).

Indian Sign Language is a language of its own with its own grammar. The rules below capture the
commonly described patterns: no articles / 'is-am-are', time words first, Subject-Object-Verb order,
negation after the verb, question words (WH) at the end. This is an APPROXIMATION - it is not a
substitute for an ISL interpreter, and the gloss should be checked by a fluent signer.
"""
import re
from typing import List

FUNCTION_WORDS = set("""
a an the is am are was were be been being do does did to of in on at by for with from as into onto
that this these those there here it its will would shall should can could may might must has had
and but or so than then very just also however
""".split())
# "has/had/have" -> HAVE is meaningful as a main verb but not as an auxiliary; we keep 'have' only.
KEEP_HAVE = {"have"}

WH_WORDS = {"what", "where", "when", "who", "whom", "whose", "why", "how", "which"}
NEGATION = {"not", "no", "never", "cannot", "nothing", "nobody"}
TIME_WORDS = {"today", "tomorrow", "yesterday", "now", "tonight", "morning", "afternoon",
              "evening", "night", "later", "soon", "before", "after", "week", "month", "year"}

IRREGULAR = {
    "went": "go", "gone": "go", "going": "go", "goes": "go", "ate": "eat", "eaten": "eat",
    "saw": "see", "seen": "see", "came": "come", "coming": "come", "made": "make",
    "took": "take", "taken": "take", "gave": "give", "given": "give", "got": "get",
    "said": "say", "thought": "think", "felt": "feel", "knew": "know", "known": "know",
    "bought": "buy", "brought": "bring", "told": "tell", "children": "child",
    "men": "man", "women": "woman", "has": "have", "had": "have", "having": "have",
    "wrote": "write", "written": "write", "ran": "run", "sat": "sit", "slept": "sleep",
    "paid": "pay", "met": "meet", "found": "find", "left": "leave", "lost": "lose",
    "doesn't": "not", "don't": "not", "didn't": "not", "isn't": "not", "aren't": "not",
    "wasn't": "not", "won't": "not", "can't": "not", "couldn't": "not", "shouldn't": "not",
    "i'm": "i", "i'll": "i", "i've": "i", "you're": "you", "he's": "he", "she's": "she",
    "we're": "we", "they're": "they", "it's": "it", "let's": "we",
}

# common verbs (base form) used to place the verb at the end of the clause (SOV)
VERBS = set("""
go come eat drink see look watch take give get make say tell ask answer think know understand
want need like love hate buy sell bring write read learn teach study work play help call meet
find lose leave stay sit stand sleep wake walk run open close start stop finish begin wait pay
send receive use try show feel hear listen speak talk sign visit live die cook clean wash wear
take pick put keep move turn pass fill sleep forget remember believe hope wish
""".split())


def _lemma(w: str) -> str:
    if w in IRREGULAR:
        return IRREGULAR[w]
    if w in VERBS or len(w) <= 3:
        return w
    if w.endswith("ies") and len(w) > 4:
        w = w[:-3] + "y"
    elif w.endswith("ing") and len(w) > 5:
        base = w[:-3]
        if len(base) > 2 and base[-1] == base[-2]:       # running -> run
            base = base[:-1]
        w = base if base in VERBS else (base + "e" if base + "e" in VERBS else base)
    elif w.endswith("ed") and len(w) > 4:
        base = w[:-2]
        if len(base) > 2 and base[-1] == base[-2]:
            base = base[:-1]
        w = base if base in VERBS else (base + "e" if base + "e" in VERBS else base)
    elif w.endswith("es") and w[:-2] in VERBS:
        w = w[:-2]
    elif w.endswith("s") and not w.endswith("ss") and len(w) > 3:
        w = w[:-1]
    return w


def _clause_gloss(tokens: List[str]) -> List[str]:
    words = []
    for t in tokens:
        t = IRREGULAR.get(t, t)
        if t in FUNCTION_WORDS and t not in KEEP_HAVE:
            continue
        words.append(t)
    lemmas = [w if w in WH_WORDS or w in NEGATION or w in TIME_WORDS else _lemma(w) for w in words]
    time = [w for w in lemmas if w in TIME_WORDS]
    wh = [w for w in lemmas if w in WH_WORDS]
    neg = [w for w in lemmas if w in NEGATION]
    rest = [w for w in lemmas if w not in TIME_WORDS and w not in WH_WORDS and w not in NEGATION]
    # SOV: move the first verb to the end of the clause when something follows it
    for i, w in enumerate(rest):
        if w in VERBS and i < len(rest) - 1 and i > 0:
            rest = rest[:i] + rest[i + 1:] + [w]
            break
    return time + rest + neg + wh


def text_to_gloss(text: str) -> List[str]:
    text = text.lower().replace("’", "'")
    clauses = re.split(r"[.!?;,\n]+|\b(?:and|but)\b", text)
    gloss: List[str] = []
    for c in clauses:
        tokens = re.findall(r"[a-z0-9]+(?:'[a-z]+)?", c)
        for g in _clause_gloss(tokens):
            if g and (not gloss or gloss[-1] != g):
                gloss.append(g)
    return [g.upper() for g in gloss]
