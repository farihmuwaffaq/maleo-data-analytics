"""Tests for LLM rewrite validation: schema, number preservation, fallback."""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from automation.insights.validation import apply_llm_rewrite, numbers_preserved, validate_insight  # noqa: E402

EXAMPLE = ROOT / "automation" / "examples" / "example_daily_insight.json"


def _example() -> dict:
    return json.loads(EXAMPLE.read_text(encoding="utf-8"))


def test_example_is_schema_valid():
    assert validate_insight(_example()) == []


def test_valid_rewrite_is_applied():
    original = _example()
    candidate = copy.deepcopy(original)
    candidate["observations"] = ["GMV rose 4.2% day-over-day."]
    candidate["recommendations"] = ["Review checkout friction."]
    merged, status = apply_llm_rewrite(original, candidate)
    assert status == {"used": True}
    assert merged["observations"] == candidate["observations"]
    assert merged["metrics"] == original["metrics"]


def test_changed_number_is_rejected():
    original = _example()
    candidate = copy.deepcopy(original)
    candidate["metrics"]["gmv"]["current"] = original["metrics"]["gmv"]["current"] + 1
    assert not numbers_preserved(original, candidate)
    merged, status = apply_llm_rewrite(original, candidate)
    assert status["used"] is False and status["reason"] == "numbers_changed"
    assert merged["metrics"] == original["metrics"]


def test_missing_required_field_is_rejected():
    original = _example()
    candidate = copy.deepcopy(original)
    del candidate["observations"]
    merged, status = apply_llm_rewrite(original, candidate)
    assert status["used"] is False and status["reason"] == "schema_invalid"
    assert merged["observations"] == original["observations"]


def test_wrong_type_is_rejected():
    original = _example()
    candidate = copy.deepcopy(original)
    candidate["recommendations"] = "not a list"
    merged, status = apply_llm_rewrite(original, candidate)
    assert status["used"] is False and status["reason"] == "schema_invalid"


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("PASS", name)
