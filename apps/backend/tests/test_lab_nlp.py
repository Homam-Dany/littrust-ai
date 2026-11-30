import json
from pathlib import Path

import pytest

from littrust.lab_nlp import analyze

CASES = json.loads((Path(__file__).parent / "data/lab_expected.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("case", CASES, ids=[f"cas-{n:02}" for n in range(1, 13)])
def test_cases_from_audit(case):
    text = case["text"]
    result = analyze(text, "fr")
    assert result["status"] == "heuristic_unvalidated"
    assert [source["code"] for source in result["sources"]] == case["sources"]
    assert {factor["code"]: factor["polarity"] for factor in result["factors"]} == case["factors"]
    assert result["expressed_trust"] == case["trust"]
    assert result["book_sentiment"] == case["book_sentiment"]
    evidence = result["sources"] + result["trust_evidence"] + result["book_evidence"]
    for factor in result["factors"]:
        evidence.extend(factor["evidence"])
    for quote in evidence:
        assert text[quote["start"] : quote["end"]] == quote["text"] != ""


def test_abstention_and_contradiction():
    text = "Je n’ai pas découvert ce livre sur BookTok. Je lui fais confiance, puis je me méfie."
    result = analyze(text, "fr")
    assert result["sources"] == []
    assert result["expressed_trust"] == "mixed"
    for language in ("en", "ar", "ary", "unknown"):
        other = analyze(text, language)
        assert other["status"] == "unsupported_language"
        assert other["expressed_trust"] == "undetermined"
        assert other["factors"] == other["sources"] == []
