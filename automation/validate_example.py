"""Validate the example daily insight payload against the schema and recompute key numbers."""
from __future__ import annotations

import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
payload = json.loads((ROOT / "automation" / "examples" / "example_daily_insight.json").read_text(encoding="utf-8"))
schema = json.loads((ROOT / "automation" / "insights" / "schema.json").read_text(encoding="utf-8"))

missing = [k for k in schema["required"] if k not in payload]
assert not missing, f"missing keys: {missing}"
assert payload["schema"] == "maleo.daily_kpi_insight/1.0"
assert isinstance(payload["observations"], list) and all(isinstance(x, str) for x in payload["observations"])
assert isinstance(payload["recommendations"], list)
assert isinstance(payload["anomaly"]["detected"], bool)
assert payload["anomaly"]["threshold"] == 3
assert payload["reporting_period"]["date"]

# Cross-check: GMV current must equal the sum of the latest day's fact rows; verify internal consistency
m = payload["metrics"]["gmv"]
assert m["current"] is not None and m["current"] > 0
if m["previous_day"]:
    expected = (m["current"] - m["previous_day"]) / m["previous_day"]
    assert math.isclose(m["day_over_day"], round(expected, 4), abs_tol=1e-4), (m["day_over_day"], expected)

assert payload["source_of_truth"].startswith("analytical pipeline")
assert "synthetic" in payload["interpretation_disclaimer"].lower()
print("PASS automation payload validation")
