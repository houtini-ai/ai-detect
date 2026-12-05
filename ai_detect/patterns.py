"""
Pattern diagnostics and text metrics — pure Python, no ML dependencies.

These heuristics explain *why* a neural detector flags a sentence. They are
derived from 70+ paired sentence tests against desklib/ai-text-detector-v1.01
(the 1.0.0 detection patterns write-up, since removed). They do not decide the
AI/Human label — the model does that — they name the patterns behind a
flagged sentence. They describe; they do not suggest rewrites.

Each finding is ``{pattern, match, start, end}``; ``start``/``end`` are
character offsets into the sentence, for highlighting.
"""

import math
import re

from .text import sent_tokenize  # noqa: F401  (re-exported: the old public home)

# ---------------------------------------------------------------------------
# Pattern data — sourced from paired sentence tests
# (the 1.0.0 detection patterns write-up, since removed)
# ---------------------------------------------------------------------------

# Base forms. Every inflection (provide/provides/provided/providing) and both
# -ize and -ise spellings are matched.
FORMAL_VERBS = (
    "provide", "offer", "deliver", "encompass", "feature", "utilize",
    "represent", "demonstrate", "ensure", "facilitate", "enable", "comprise",
    "implement", "incorporate", "address", "achieve", "maintain", "enhance",
    "optimize", "operate",
)
# These are just as often nouns ("new features", "email addresses", "special
# offers"). Only count them as verbs when the words either side say so.
_NOUN_OR_VERB = {"feature", "address", "offer"}
_NOUN_CUE_BEFORE = (r"(?:a|an|the|this|that|these|those|its|their|our|your|his|her|my|new|key|"
                    r"main|many|several|some|few|more|most|other|all|both|no|of|with|and|or|"
                    r"special|email|ip|web|two|three|four|five|six|\d+|"
                    r"\w+(?:ive|ous|ful|ble|al|ic|ed|ing|ty))")
_VERB_CUE_AFTER = (r"(?:a|an|the|this|that|these|those|its|their|our|your|his|her|up|over|"
                   r"more|several|many|multiple|numerous|some|all|both|you|users|\d+|"
                   r"\w+(?:ive|ent|ant|ous|ful|ble|ed|ing|al|ic))")

# Matched at start of sentence (case-insensitive)
FORMAL_TRANSITIONS = [
    "Additionally",
    "Furthermore",
    "Moreover",
    "In conclusion",
    "Consequently",
    "Nevertheless",
    "Nonetheless",
    "Subsequently",
    "Conversely",
    "In terms of",
]

# Matched anywhere (case-insensitive, whole phrase)
FORMAL_TRANSITION_PHRASES = [
    "It's important to note that",
    "It's worth noting that",
    "It is important to note",
    "It is worth noting",
    "This represents a significant",
    "This represents a major",
]

AI_SLOP = [
    "delve", "leverage", "unlock", "seamless", "robust",
    "cutting-edge", "game-changer", "revolutionize", "groundbreaking",
    "elevate", "empower", "synergy", "paradigm", "holistic",
    "innovative", "strategic", "streamline", "landscape",
    "tapestry", "multifaceted", "spearhead", "underscore",
    "realm", "foster", "crucially", "notably", "remarkably",
]

VAGUE_ABSTRACTIONS = [
    "several leading",
    "a wide range of",
    "a range of",
    "a variety of",
    "a number of",
    "various",
    "numerous",
    "multiple",
]

FLAGGY_ADVERBS = [
    "noticeably",
    "significantly",
    "comprehensively",
    "effectively",
    "particularly",
    "fundamentally",
    "substantially",
    "predominantly",
    "inherently",
]

_APOSTROPHES = str.maketrans({"’": "'", "‘": "'", "ʼ": "'"})


def _inflected(word):
    """A regex fragment matching a word and its regular inflections, in both
    -ize and -ise spellings."""
    stem = re.escape(word[:-1] if word.endswith("e") else word)
    stem = stem.replace("iz", "i[sz]")
    if word.endswith("e"):
        return stem + r"(?:e|es|ed|ing)"
    if word.endswith("s"):
        return stem + r"(?:es|ed|ing)?"
    return stem + r"(?:s|es|ed|ing)?"


_FORMAL_VERB_RX = {
    base: re.compile(r"\b" + _inflected(base) + r"\b", re.IGNORECASE)
    for base in FORMAL_VERBS
}
_SLOP_RX = [(w, re.compile(r"\b" + _inflected(w) + r"\b", re.IGNORECASE)) for w in AI_SLOP]
_VAGUE_RX = [(p, re.compile(r"\b" + re.escape(p) + r"\b", re.IGNORECASE))
             for p in VAGUE_ABSTRACTIONS]
_ADVERB_RX = {a: re.compile(r"\b" + a + r"\b", re.IGNORECASE) for a in FLAGGY_ADVERBS}
_FOR_WHO_RX = re.compile(r"^For\s+\w+[\w\s]*?\s+who\s+")
_NOUN_BEFORE_RX = re.compile(r"\b" + _NOUN_CUE_BEFORE + r"\s+$", re.IGNORECASE)
_VERB_AFTER_RX = re.compile(r"^\s+" + _VERB_CUE_AFTER + r"\b", re.IGNORECASE)


def _is_verb_use(text, match):
    """For words that are nouns as often as verbs: a determiner or adjective in
    front means noun; an object-like word behind means verb."""
    if _NOUN_BEFORE_RX.search(text[:match.start()]):
        return False
    return bool(_VERB_AFTER_RX.match(text[match.end():]))


def diagnose_sentence(text):
    """Check a sentence for patterns that tend to trigger AI detection.

    Returns a list of {pattern, match, start, end} findings.
    """
    findings = []
    text = text.translate(_APOSTROPHES)  # same length, so offsets still hold
    lower = text.lower()

    def add(pattern, match, start, end):
        findings.append({"pattern": pattern, "match": match, "start": start, "end": end})

    # 1. Formal verbs, any inflection
    for base in FORMAL_VERBS:
        for m in _FORMAL_VERB_RX[base].finditer(text):
            if base in _NOUN_OR_VERB and not _is_verb_use(text, m):
                continue
            add("formal_verb", m.group(0).lower(), m.start(), m.end())
            break

    # 2. Formal transitions at start of sentence
    for transition in FORMAL_TRANSITIONS:
        if lower.startswith(transition.lower()):
            add("formal_transition", transition, 0, len(transition))
            break  # only one start-of-sentence match

    # 3. Formal transition phrases anywhere
    for phrase in FORMAL_TRANSITION_PHRASES:
        at = lower.find(phrase.lower())
        if at >= 0:
            add("formal_transition", phrase, at, at + len(phrase))

    # 4. "For X who Y" AI frame
    m = _FOR_WHO_RX.match(text)
    if m:
        add("ai_frame", "For [X] who [Y]", m.start(), m.end())

    # 5. AI slop words, any inflection
    for _word, rx in _SLOP_RX:
        m = rx.search(text)
        if m:
            add("ai_slop", m.group(0).lower(), m.start(), m.end())

    # 6. Vague abstractions (longest phrase wins: "a wide range of" not also "a range of")
    taken = []
    for phrase, rx in _VAGUE_RX:
        m = rx.search(text)
        if m and not any(s <= m.start() < e for s, e in taken):
            taken.append((m.start(), m.end()))
            add("vague_abstraction", phrase, m.start(), m.end())

    # 7. Flaggy adverbs
    for adverb in FLAGGY_ADVERBS:
        m = _ADVERB_RX[adverb].search(text)
        if m:
            add("flaggy_adverb", adverb, m.start(), m.end())

    return findings


def calculate_sdsl(sentences):
    """Sentence-length standard deviation and coefficient of variation.

    Uniform sentence length is a weak but real AI signal — humans vary their
    rhythm more. Returns mean/stddev/cv and a plain-English verdict.
    """
    if not sentences:
        return {"mean": 0, "stddev": 0, "cv": 0, "verdict": "no text"}

    lengths = [len(s.split()) for s in sentences]
    n = len(lengths)
    mean = sum(lengths) / n
    if n < 2 or mean == 0:
        return {"mean": round(mean, 1), "stddev": 0, "cv": 0, "verdict": "too short to measure"}

    variance = sum((length - mean) ** 2 for length in lengths) / n
    stddev = math.sqrt(variance)
    cv = stddev / mean

    if cv < 0.3:
        verdict = "very uniform (AI-like)"
    elif cv < 0.5:
        verdict = "somewhat uniform"
    else:
        verdict = "natural variation"

    return {
        "mean": round(mean, 1),
        "stddev": round(stddev, 1),
        "cv": round(cv, 2),
        "verdict": verdict,
        "sentence_count": n,
        "lengths": lengths,
    }


def count_pattern_totals(sentences_data, only_label=None):
    """Summarise pattern counts across sentences. ``only_label="AI"`` counts
    just the findings on AI-labelled sentences (the ones the CLI prints)."""
    totals = {}
    for r in sentences_data:
        if r is None or (only_label and r.get("label") != only_label):
            continue
        for d in r.get("diagnostics", []):
            p = d["pattern"]
            totals[p] = totals.get(p, 0) + 1
    return totals
