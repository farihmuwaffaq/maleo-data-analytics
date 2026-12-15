"""LLM output validation layer for the optional rewrite hook.

The LLM only rewrites text; it must never change numbers or break the schema.
This module provides:
- ``validate_insight`` — jsonschema validation against automation/insights/schema.json
- ``numbers_preserved`` — checks every metric value from the rule-based payload is unchanged
- ``apply_llm_rewrite`` — validates a candidate rewrite and falls back safely on failure
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = ROOT / "automation" / "insights" / "schema.json"


def load_schema() -> dict:
    return json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


def validate_insight(payload: dict[str, Any]) -> list[str]:
    """Return list of validation errors (empty list = valid)."""
    validator = Draft202012Validator(load_schema())
    return [f"{list(e.path)}: {e.message}" for e in validator.iter_errors(payload)]


def _metric_numbers(payload: dict) -> dict:
    return {k: v for k, v in payload.get("metrics", {}).items()}


def numbers_preserved(original: dict, candidate: dict) -> bool:
    """LLM output must not alter any metric block, anomaly, or reporting period."""
    return (
        _metric_numbers(original) == _metric_numbers(candidate)
        and original.get("anomaly") == candidate.get("anomaly")
        and original.get("reporting_period") == candidate.get("reporting_period")
    )


def apply_llm_rewrite(original: dict, candidate: dict) -> tuple[dict, dict]:
    """Validate an LLM rewrite and merge allowed text fields only.

    Returns (merged_payload, status). If candidate is invalid or changes numbers,
    returns the original payload with an ``ai_layer`` failure status.
    """
    errors = validate_insight(candidate)
    if errors:
        out = dict(original)
        out["ai_layer"] = {"used": False, "reason": "schema_invalid", "errors": errors[:5]}
        return out, out["ai_layer"]
    if not numbers_preserved(original, candidate):
        out = dict(original)
        out["ai_layer"] = {"used": False, "reason": "numbers_changed"}
        return out, out["ai_layer"]

    merged = dict(original)
    for key in ("observations", "recommendations"):
        merged[key] = candidate[key]
    merged["ai_layer"] = {"used": True}
    return merged, merged["ai_layer"]
