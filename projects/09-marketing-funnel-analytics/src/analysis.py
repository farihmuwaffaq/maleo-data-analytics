"""Project 09 — Marketing Funnel & Conversion Analytics.

Aggregate conversion analysis (proxy funnel) on synthetic content-level data.
Views → Product Impressions → Product Clicks → Orders → GMV.
No event-level user tracking: ratios are aggregate proxies, not unique-user funnel.
Run: python projects/09-marketing-funnel-analytics/src/analysis.py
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
from src.transformation.analytics import content_funnel_table, funnel_metrics, segment_by_medians  # noqa: E402


SEGMENT_RULES = [
    ("High Views - High Conversion", "views", "click_to_order_rate"),
    ("High Views - Low Conversion", "views", "click_to_order_rate"),
    ("Low Views - High Conversion", "views", "click_to_order_rate"),
    ("Low Views - Low Conversion", "views", "click_to_order_rate"),
    ("High CTR - Low Order Rate", "ctr", "click_to_order_rate"),
    ("Low CTR - High Order Rate", "ctr", "click_to_order_rate"),
    ("High GMV - High Refund Rate", "gmv", "refund_rate"),
    ("High Engagement - Low GMV", "engagement_total", "gpm"),
]


def analyze(fact: pd.DataFrame, dim_content: pd.DataFrame, dim_product: pd.DataFrame,
            dim_brand: pd.DataFrame, dim_platform: pd.DataFrame) -> dict:
    d = content_funnel_table(fact, dim_content, dim_product, dim_brand, dim_platform)

    overall = funnel_metrics(d)
    funnel_steps = [
        {"stage": "Video Views", "value": overall["views"], "step_conversion": None},
        {"stage": "Product Impressions", "value": overall["product_impressions"], "step_conversion": overall["impression_per_view"]},
        {"stage": "Product Clicks", "value": overall["product_clicks"], "step_conversion": overall["ctr"]},
        {"stage": "Orders", "value": overall["orders"], "step_conversion": overall["click_to_order_rate"]},
    ]

    # Drop-off by dimension
    def stage_table(col: str) -> pd.DataFrame:
        g = d.groupby(col, as_index=False).agg(
            views=("views", "sum"), impressions=("product_impressions", "sum"),
            clicks=("product_clicks", "sum"), orders=("orders", "sum"), gmv=("gmv", "sum"),
        )
        g["impression_per_view"] = g.apply(lambda r: ratio(r, "impressions", "views"), axis=1)
        g["ctr"] = g.apply(lambda r: ratio(r, "clicks", "impressions"), axis=1)
        g["click_to_order_rate"] = g.apply(lambda r: ratio(r, "orders", "clicks"), axis=1)
        g["gmv_per_view"] = g.apply(lambda r: ratio(r, "gmv", "views"), axis=1)
        return g

    by_product = stage_table("product_name")
    by_pillar = stage_table("content_pillar")
    by_creator = stage_table("creator_id")
    by_campaign = stage_table("campaign_id")
    by_objective = stage_table("content_objective")

    # Bottleneck: stage with lowest step conversion relative to its median across segments
    seg = segment_by_medians(d, "views", "click_to_order_rate")
    seg2 = segment_by_medians(d, "ctr", "click_to_order_rate")
    seg3 = segment_by_medians(d, "gmv", "refund_rate")
    seg4 = segment_by_medians(d, "engagement_total", "gpm")

    def seg_counts(s: pd.DataFrame, a: str, b: str) -> pd.DataFrame:
        g = s.groupby(["seg_a", "seg_b"], as_index=False).agg(
            n_content=("content_id", "count"), views=("views", "sum"), orders=("orders", "sum"), gmv=("gmv", "sum"),
        )
        g["avg_click_to_order_rate"] = g["orders"] / g["n_content"].replace(0, np.nan)
        return g

    segments = {
        "views_vs_conversion": seg_counts(seg, "views", "click_to_order_rate"),
        "ctr_vs_order": seg_counts(seg2, "ctr", "click_to_order_rate"),
        "gmv_vs_refund": seg_counts(seg3, "gmv", "refund_rate"),
        "engagement_vs_gpm": seg_counts(seg4, "engagement_total", "gpm"),
    }

    findings = []
    if overall["impression_per_view"] < 0.3:
        findings.append({"finding": "Product impression coverage per video view is low", "stage": "Video Views -> Product Impressions",
                         "metric": "impression_per_view", "value": overall["impression_per_view"],
                         "recommendation": "Add clearer product attachment and on-screen product cues."})
    if overall["click_to_order_rate"] < overall["ctr"]:
        findings.append({"finding": "Click-to-order conversion is the weaker of the two mid-funnel steps", "stage": "Product Clicks -> Orders",
                         "metric": "click_to_order_rate", "value": overall["click_to_order_rate"],
                         "recommendation": "Review product page, price, and checkout friction."})
    high_views_low = seg[(seg["seg_a"] == "High") & (seg["seg_b"] == "Low")]
    if len(high_views_low):
        findings.append({"finding": f"{len(high_views_low)} content items have above-median views but below-median click-to-order rate",
                         "stage": "Product Clicks -> Orders", "metric": "click_to_order_rate",
                         "value": float(high_views_low["click_to_order_rate"].mean()),
                         "recommendation": "Re-target high-traffic content with stronger offer and checkout path."})

    return {
        "overall": overall,
        "funnel_steps": funnel_steps,
        "by_product": by_product,
        "by_pillar": by_pillar,
        "by_creator": by_creator,
        "by_campaign": by_campaign,
        "by_objective": by_objective,
        "segments": segments,
        "findings": findings,
    }


def main() -> None:
    from src.warehouse.local_warehouse import build_warehouse

    csv_dir = ROOT / "data" / "synthetic" / "medium"
    con = build_warehouse(str(ROOT / "analytics.duckdb"), str(csv_dir))
    fact = con.execute("SELECT * FROM silver.fact_content_performance").df()
    dims = {n: pd.read_csv(csv_dir / f"{n}.csv") for n in ("dim_content", "dim_product", "dim_brand", "dim_platform")}
    res = analyze(fact, dims["dim_content"], dims["dim_product"], dims["dim_brand"], dims["dim_platform"])
    out = ROOT / "projects" / "09-marketing-funnel-analytics" / "outputs"
    out.mkdir(parents=True, exist_ok=True)
    for key in ("by_product", "by_pillar", "by_creator", "by_campaign", "by_objective"):
        res[key].to_csv(out / f"{key}.csv", index=False)
    for key, table in res["segments"].items():
        table.to_csv(out / f"segment_{key}.csv", index=False)
    (out / "funnel_summary.json").write_text(json.dumps({"overall": res["overall"], "steps": res["funnel_steps"], "findings": res["findings"]}, indent=2, default=str))
    print(json.dumps({"overall": res["overall"], "findings": len(res["findings"])}, indent=2, default=str))


if __name__ == "__main__":
    main()
