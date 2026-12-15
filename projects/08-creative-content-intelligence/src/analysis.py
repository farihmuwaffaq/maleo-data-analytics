"""Project 08 — Creative & Content Intelligence.

Analyzes associations between creative attributes and performance outcomes.
Descriptive/associational only: no causal claims. Synthetic data.
Run: python projects/08-creative-content-intelligence/src/analysis.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from src.metrics.kpi import ratio  # noqa: E402
from src.transformation.analytics import enrich  # noqa: E402


DURATION_BINS = [0, 15, 30, 60, 120, 999]
DURATION_LABELS = ["<=15s", "16-30s", "31-60s", "61-120s", ">120s"]


def analyze(fact: pd.DataFrame, dim_content: pd.DataFrame, dim_product: pd.DataFrame,
            dim_brand: pd.DataFrame, dim_platform: pd.DataFrame) -> dict:
    d = enrich(fact, dim_content, dim_product, dim_brand, dim_platform)
    d["completion_rate"] = np.where(d["views"] > 0, d["completed_views"] / d["views"], np.nan)
    d["ctr_calc"] = np.where(d["product_impressions"] > 0, d["product_clicks"] / d["product_impressions"], np.nan)
    d["gpm_calc"] = np.where(d["views"] > 0, d["gmv"] * 1000.0 / d["views"], np.nan)
    d["er_calc"] = np.where(d["views"] > 0, d["engagement_total"] / d["views"], np.nan)
    d["c2o_calc"] = np.where(d["product_clicks"] > 0, d["orders"] / d["product_clicks"], np.nan)
    d["duration_bucket"] = pd.cut(d["video_duration_sec"], bins=DURATION_BINS, labels=DURATION_LABELS)

    def group(col: str) -> pd.DataFrame:
        g = d.groupby(col, as_index=False).agg(
            n_content=("content_id", "nunique"), views=("views", "sum"),
            impressions=("product_impressions", "sum"), clicks=("product_clicks", "sum"),
            orders=("orders", "sum"), gmv=("gmv", "sum"), revenue=("revenue", "sum"),
            engagement=("engagement_total", "sum"), completed=("completed_views", "sum"),
        )
        g["ctr"] = g.apply(lambda r: ratio(r, "clicks", "impressions"), axis=1)
        g["gpm"] = g.apply(lambda r: ratio(r, "gmv", "views", 1000), axis=1)
        g["er"] = g.apply(lambda r: ratio(r, "engagement", "views"), axis=1)
        g["click_to_order_rate"] = g.apply(lambda r: ratio(r, "orders", "clicks"), axis=1)
        g["completion_rate"] = g.apply(lambda r: ratio(r, "completed", "views"), axis=1)
        return g.sort_values("gpm", ascending=False)

    tables = {
        "by_pillar": group("content_pillar"),
        "by_template": group("template"),
        "by_tonality": group("caption_tonality"),
        "by_footage": group("footage_category"),
        "by_duration": group("duration_bucket"),
        "by_publish_hour": group("publish_hour"),
        "by_supers": group("supers_category"),
        "by_paid": group("is_paid"),
    }

    # Associational correlations on content-level ratios (Spearman)
    corr_cols = ["video_duration_sec", "creative_frames", "supers_per_frame", "er_calc", "ctr_calc", "gpm_calc", "completion_rate", "c2o_calc"]
    corr = d[corr_cols].corr(method="spearman").round(3)

    # Confidence interval for top vs rest on GPM (bootstrap)
    def bootstrap_ci(series: pd.Series, n: int = 500, seed: int = 7) -> list[float]:
        s = series.dropna().to_numpy()
        if len(s) < 2:
            return [float("nan"), float("nan")]
        rng = np.random.default_rng(seed)
        means = [rng.choice(s, len(s), replace=True).mean() for _ in range(n)]
        return [float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))]

    ci = {}
    for col in ("template", "caption_tonality", "content_pillar"):
        ci[col] = {}
        for key, grp in d.groupby(col):
            ci[col][str(key)] = {
                "n": int(len(grp)),
                "gpm_mean": float(grp["gpm_calc"].mean()) if len(grp) else float("nan"),
                "gpm_ci95": bootstrap_ci(grp["gpm_calc"]),
            }

    # Outliers via IQR on GPM
    q1, q3 = d["gpm_calc"].quantile([0.25, 0.75])
    iqr = q3 - q1
    outliers = d[(d["gpm_calc"] > q3 + 1.5 * iqr) | (d["gpm_calc"] < q1 - 1.5 * iqr)]

    findings = []
    pillar = tables["by_pillar"]
    if len(pillar):
        top = pillar.iloc[0]
        findings.append({
            "finding": f"Pillar '{top['content_pillar']}' has the highest GPM in this synthetic dataset",
            "evidence": {"gpm": float(top["gpm"]), "n_content": int(top["n_content"])},
            "recommendation": "Test more concepts in this pillar; validate with a controlled experiment before scaling.",
            "confidence": "associational; small sample per pillar may limit stability",
        })
    dur = tables["by_duration"].dropna(subset=["duration_bucket"])
    if len(dur):
        best = dur.sort_values("completion_rate", ascending=False).iloc[0]
        findings.append({
            "finding": f"Duration bucket {best['duration_bucket']} has the highest completion rate",
            "evidence": {"completion_rate": float(best["completion_rate"]), "n_content": int(best["n_content"])},
            "recommendation": "Use this duration range as a baseline for future creative tests.",
            "confidence": "descriptive; duration interacts with content type and pillar",
        })

    return {
        "tables": tables,
        "correlation": corr,
        "confidence_intervals": ci,
        "outliers": outliers[["content_id", "content_pillar", "template", "gpm_calc", "views", "gmv"]].head(20),
        "n_outliers": int(len(outliers)),
        "findings": findings,
    }


def main() -> None:
    from src.warehouse.local_warehouse import build_warehouse

    csv_dir = ROOT / "data" / "synthetic" / "medium"
    con = build_warehouse(str(ROOT / "analytics.duckdb"), str(csv_dir))
    fact = con.execute("SELECT * FROM silver.fact_content_performance").df()
    dims = {n: pd.read_csv(csv_dir / f"{n}.csv") for n in ("dim_content", "dim_product", "dim_brand", "dim_platform")}
    res = analyze(fact, dims["dim_content"], dims["dim_product"], dims["dim_brand"], dims["dim_platform"])
    out = ROOT / "projects" / "08-creative-content-intelligence" / "outputs"
    out.mkdir(parents=True, exist_ok=True)
    for name, table in res["tables"].items():
        table.to_csv(out / f"{name}.csv", index=False)
    res["correlation"].to_csv(out / "correlation.csv")
    (out / "findings.json").write_text(json.dumps(res["findings"], indent=2, default=str))
    print("tables:", list(res["tables"]))
    print("outliers:", res["n_outliers"], "findings:", len(res["findings"]))


if __name__ == "__main__":
    main()
