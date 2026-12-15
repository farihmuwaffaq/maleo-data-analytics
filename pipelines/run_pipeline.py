"""End-to-end local pipeline runner.

Steps: generate synthetic CSVs → build warehouse (bronze/silver/gold) → quality checks
→ run projects 07/08/09 analyses → daily insights JSON. Idempotent on rerun.

Usage:
  python pipelines/run_pipeline.py --scale small|medium|large [--seed 42]
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--scale", default="medium", choices=["small", "medium", "large"])
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    t0 = time.perf_counter()
    from src.synthetic.generator import generate, write_csvs
    csv_dir = ROOT / "data" / "synthetic" / args.scale
    write_csvs(generate(args.scale, args.seed), csv_dir)
    t_gen = time.perf_counter() - t0

    t1 = time.perf_counter()
    from src.warehouse.local_warehouse import build_warehouse
    db_path = ROOT / "analytics.duckdb"
    con = build_warehouse(str(db_path), str(csv_dir))
    t_load = time.perf_counter() - t1

    from src.validation.quality import run_quality_checks, quality_report
    qdf = run_quality_checks(con, str(csv_dir))
    q = quality_report(qdf)
    print("quality:", q)

    t2 = time.perf_counter()
    import pandas as pd
    fact = con.execute("SELECT * FROM silver.fact_content_performance").df()
    dims = {n: pd.read_csv(csv_dir / f"{n}.csv") for n in ("dim_content", "dim_product", "dim_brand", "dim_platform")}

    import importlib.util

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
    t_analysis = time.perf_counter() - t2

    # persist analysis outputs
    for proj, payload in (
        ("07-ecommerce-performance-analytics", r07),
        ("08-creative-content-intelligence", r08),
        ("09-marketing-funnel-analytics", r09),
    ):
        out = ROOT / "projects" / proj / "outputs"
        out.mkdir(parents=True, exist_ok=True)
        if "by_product" in payload and proj.startswith("07"):
            payload["by_product"].to_csv(out / "product_performance.csv", index=False)
        if "tables" in payload:
            for k, v in payload["tables"].items():
                v.to_csv(out / f"{k}.csv", index=False)
            payload["correlation"].to_csv(out / "correlation.csv")
        if "segments" in payload:
            for k, v in payload["segments"].items():
                v.to_csv(out / f"segment_{k}.csv", index=False)
            payload["by_product"].to_csv(out / "by_product.csv", index=False)
            payload["by_pillar"].to_csv(out / "by_pillar.csv", index=False)

    # daily insights (rule-based fallback; optional LLM hook)
    from automation.insights.generate_insights import generate_daily_insight
    insight = generate_daily_insight(fact, r07, r09)
    insight_dir = ROOT / "automation" / "examples"
    insight_dir.mkdir(parents=True, exist_ok=True)
    (insight_dir / "example_daily_insight.json").write_text(json.dumps(insight, indent=2, default=str))

    timings = {
        "scale": args.scale,
        "seed": args.seed,
        "rows_fact": int(len(fact)),
        "generate_sec": round(t_gen, 3),
        "warehouse_load_sec": round(t_load, 3),
        "analysis_sec": round(t_analysis, 3),
        "quality": q,
    }
    bench_dir = ROOT / "docs" / "benchmarks"
    bench_dir.mkdir(parents=True, exist_ok=True)
    (bench_dir / f"pipeline_{args.scale}.json").write_text(json.dumps(timings, indent=2))
    print(json.dumps(timings, indent=2))


if __name__ == "__main__":
    main()
