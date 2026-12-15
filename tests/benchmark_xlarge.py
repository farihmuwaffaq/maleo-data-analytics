# -*- coding: utf-8 -*-
"""Optional ~1M content-row benchmark for the maleo pipeline.

Extends the generator's SCALE_N table in-memory only; no production behavior changes.
Run: python tests/benchmark_xlarge.py
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.synthetic import generator
from src.warehouse.local_warehouse import build_warehouse
from src.validation.quality import run_quality_checks, quality_report


def run(scale: str, content_rows: int, seed: int = 42):
    generator.SCALE_N[scale] = content_rows
    t0 = time.perf_counter()
    csv_dir = ROOT / "data" / "synthetic" / f"bench_{scale}"
    csv_dir.mkdir(parents=True, exist_ok=True)
    generator.write_csvs(generator.generate(scale, seed), csv_dir)
    t_gen = time.perf_counter() - t0

    t1 = time.perf_counter()
    db_path = ROOT / f"analytics_bench_{scale}.duckdb"
    if db_path.exists():
        db_path.unlink()
    con = build_warehouse(str(db_path), str(csv_dir))
    t_load = time.perf_counter() - t1

    t2 = time.perf_counter()
    qdf = run_quality_checks(con, str(csv_dir))
    q = quality_report(qdf)
    t_q = time.perf_counter() - t2
    rows = con.execute("SELECT COUNT(*) FROM silver.fact_content_performance").fetchone()[0]
    storage = db_path.stat().st_size
    con.close()
    db_path.unlink(missing_ok=True)
    for f in csv_dir.glob("*.csv"):
        f.unlink()

    return {
        "scale": scale,
        "content_rows": content_rows,
        "fact_rows": int(rows),
        "generate_sec": round(t_gen, 3),
        "warehouse_load_sec": round(t_load, 3),
        "quality_sec": round(t_q, 3),
        "quality": q,
        "storage_bytes": storage,
        "environment": "local DuckDB, single-machine, synthetic data, Python 3.15 / Windows",
    }


if __name__ == "__main__":
    results = []
    for scale, n in (("xlarge", 1_000_000),):
        print("benchmark", scale, n, "...")
        try:
            r = run(scale, n)
            results.append(r)
            print(json.dumps(r, indent=2))
        except Exception as e:
            print("FAIL", scale, repr(e))
    (ROOT / "docs" / "benchmarks" / "pipeline_xlarge.json").write_text(json.dumps(results, indent=2))
    print("wrote", ROOT / "docs" / "benchmarks" / "pipeline_xlarge.json")
