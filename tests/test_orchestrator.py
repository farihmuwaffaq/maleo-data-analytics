"""Tests for the resilient orchestrator (retry, manifest, idempotency)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from pipelines.orchestrator import _run_with_retry, run  # noqa: E402


def test_retry_succeeds_after_transient_failure():
    calls = {"n": 0}

    def flaky():
        calls["n"] += 1
        if calls["n"] < 3:
            raise RuntimeError("transient")
        return {"ok": True}

    res = _run_with_retry("flaky", flaky, retries=2)
    assert res["status"] == "PASS"
    assert len(res["attempts"]) == 3
    assert [a["status"] for a in res["attempts"]] == ["FAIL", "FAIL", "PASS"]


def test_retry_exhausted_reports_fail():
    def always_fail():
        raise ValueError("permanent")

    res = _run_with_retry("bad", always_fail, retries=1)
    assert res["status"] == "FAIL"
    assert len(res["attempts"]) == 2


def test_quality_failure_is_caught_as_step_failure(monkeypatch=None):
    from pipelines.orchestrator import _run_with_retry as r
    res = r("q", lambda: (_ for _ in ()).throw(RuntimeError("quality checks failed")), retries=0)
    assert res["status"] == "FAIL" and "quality checks failed" in res["attempts"][0]["error"]


def test_small_run_writes_manifest_and_is_idempotent():
    m1 = run("small", 42, retries=0)
    m2 = run("small", 42, retries=0)
    assert m1["status"] == "PASS" and m2["status"] == "PASS"
    assert [s["step"] for s in m1["steps"]] == ["generate", "warehouse", "quality", "analyse", "insights"]
    manifest = ROOT / "docs" / "benchmarks" / "orchestrator_small.json"
    assert manifest.exists()


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("PASS", name)
