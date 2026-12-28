"""The verdict in words: it says when there isn't enough to go on, and the
label the CLI, the MCP server and saved scripts read never changes."""

import pytest

from ai_detect.analyze import assess, headline


def _report(words, pct, **extra):
    return {"words": words, "document_ai_pct": pct, "sentences": [],
            "operating_point": {"calibrated_document_pct": pct}, **extra}


@pytest.mark.parametrize("words, pct, label, says", [
    (77, 61.7, "Likely AI", "Not enough text to tell"),
    (77, 2.0, "Likely human", "Not enough text to tell"),
    (900, 95.0, "Likely AI", "Likely AI"),
    (900, 4.5, "Likely human", "Likely human"),
    (900, 52.0, "Uncertain", "Uncertain"),
])
def test_headline_follows_the_text_length(words, pct, label, says):
    a = assess(_report(words, pct))
    assert (a["label"], a["headline"]) == (label, says)


def test_a_split_ensemble_does_not_claim_the_text_is_short():
    a = assess(_report(2000, 68.0, ensemble={"document_agreement": 2}), n_models=5)
    assert a["confidence"] == "low" and a["label"] == "Likely AI"
    assert a["headline"] == "The models disagree"


def test_scans_saved_before_the_field_existed():
    assert headline({"label": "Likely AI", "confidence": "low", "words": 80, "notes": []}) == "Not enough text to tell"
    assert headline({"label": "Likely AI", "confidence": "high", "words": 800}) == "Likely AI"
    assert headline({}) == ""
