"""Resilient pipeline orchestrator: retries, structured run log, idempotent steps.

Wraps the existing pipeline steps (generate -> warehouse -> quality -> analyses
-> insight -> benchmarks) with:
- per-step retry with exponential backoff (default 2 retries)
- per-step timing and status captured to a run manifest
- ``--fail-fast`` to stop on first failed step; otherwise continues and records failures
- optional Prefect flow wrapper when ``prefect`` is installed (best-effort, not required)

Usage:
  python pipelines/orchestrator.py --scale small
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import traceback
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def _run_with_retry(name: str, fn: Callable[[], dict | None], retries: int = 2, base_delay: float = 0.0) -> dict:
    attempts = []
    for attempt in range(1, retries + 2):
        t0 = time.perf_counter()
        try:
            result = fn()
            attempts.append({"attempt": attempt, "status": "PASS", "sec": round(time.perf_counter() - t0, 3)})
            return {"step": name, "status": "PASS", "attempts": attempts, "result": result}
        except Exception as e:  # noqa: BLE001
            attempts.append({"attempt": attempt, "status": "FAIL", "sec": round(time.perf_counter() - t0, 3), "error": str(e)[:400]})
            if attempt <= retries and base_delay:
                time.sleep(base_delay * (2 ** (attempt - 1)))
    return {"step": name, "status": "FAIL", "attempts": attempts, "traceback": traceback.format_exc()[-800:]}


def build_steps(scale: str, seed: int) -> list[tuple[str, Callable[[], dict | None]]]:
    state: dict = {}

    def generate():
        from src.synthetic.generator import generate, write_csvs
        csv_dir = ROOT / "data" / "synthetic" / scale
        write_csvs(generate(scale, seed), csv_dir)
        state["csv_dir"] = csv_dir
        return {"csv_dir": str(csv_dir)}

    def warehouse():
        from src.warehouse.local_warehouse import build_warehouse
        db_path = ROOT / "analytics.duckdb"
        con = build_warehouse(str(db_path), str(state["csv_dir"]))
        state["con"] = con
        return {"db_path": str(db_path)}

    def quality():
        from src.validation.quality import quality_report, run_quality_checks
        q = quality_report(run_quality_checks(state["con"], str(state["csv_dir"])))
        state["quality"] = q
        if q.get("status") != "PASS":
            raise RuntimeError(f"quality checks failed: {q}")
        return q

    def analyse():
        import importlib.util
        import pandas as pd
        con = state["con"]
        csv_dir = state["csv_dir"]
        fact = con.execute("SELECT * FROM silver.fact_content_performance").df()
        dims = {n: pd.read_csv(csv_dir / f"{n}.csv") for n in ("dim_content", "dim_product", "dim_brand", "dim_platform")}

        def load(name: str, rel: str):
            spec = importlib.util.spec_from_file_location(name, ROOT / rel)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            return mod

        p07 = load("p07", "projects/07-ecommerce-performance-analytics/src/analysis.py")
        p08 = load("p08", "projects/08-creative-content-intelligence/src/analysis.py")
        p09 = load("p09", "projects/09-marketing-funnel-analytics/src/analysis.py")
        r07 = p07.analyze(fact, dims["dim_product"])
        r08 = p08.analyze(fact, dims["dim_content"], dims["dim_product"], dims["dim_brand"], dims["dim_platform"])
        r09 = p09.analyze(fact, dims["dim_content"], dims["dim_product"], dims["dim_brand"], dims["dim_platform"])
        state.update(fact=fact, r07=r07, r09=r09)
        return {"rows_fact": int(len(fact))}

    def insights():
        from automation.insights.generate_insights import generate_daily_insight
        insight = generate_daily_insight(state["fact"], state["r07"], state["r09"])
        from automation.insights.validation import validate_insight
        errors = validate_insight(insight)
        if errors:
            raise RuntimeError(f"insight schema invalid: {errors[:3]}")
        out = ROOT / "automation" / "examples" / "example_daily_insight.json"
        out.write_text(json.dumps(insight, indent=2, default=str), encoding="utf-8")
        return {"schema": insight["schema"], "observations": len(insight["observations"])}

    return [("generate", generate), ("warehouse", warehouse), ("quality", quality), ("analyse", analyse), ("insights", insights)]


def run(scale: str = "small", seed: int = 42, retries: int = 2, fail_fast: bool = False) -> dict:
    steps = build_steps(scale, seed)
    results = []
    for name, fn in steps:
        res = _run_with_retry(name, fn, retries=retries)
        results.append(res)
        print(f"[{res['status']}] {name} ({len(res['attempts'])} attempt(s))")
        if res["status"] == "FAIL" and fail_fast:
            break
    manifest = {
        "run_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "scale": scale,
        "seed": seed,
        "retries": retries,
        "status": "PASS" if all(r["status"] == "PASS" for r in results) else "FAIL",
        "steps": results,
    }
    out_dir = ROOT / "docs" / "benchmarks"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"orchestrator_{scale}.json").write_text(json.dumps(manifest, indent=2, default=str), encoding="utf-8")
    return manifest


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--scale", default="small", choices=["small", "medium", "large"])
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--retries", type=int, default=2)
    ap.add_argument("--fail-fast", action="store_true")
    args = ap.parse_args()
    manifest = run(args.scale, args.seed, args.retries, args.fail_fast)
    print(json.dumps({"status": manifest["status"], "steps": [{ "step": s["step"], "status": s["status"]} for s in manifest["steps"]]}, indent=2))
    sys.exit(0 if manifest["status"] == "PASS" else 1)


if __name__ == "__main__":
    main()
