"""Project 07 — E-commerce & Social Commerce Analytics.

Reads the local warehouse (DuckDB) or synthetic CSVs and produces:
  - executive KPI table
  - product performance table
  - period growth
  - business findings
Run: python projects/07-ecommerce-performance-analytics/src/analysis.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from src.metrics.kpi import kpi_summary, period_growth, ratio  # noqa: E402


def analyze(fact: pd.DataFrame, dim_product: pd.DataFrame) -> dict:
    d = fact.merge(dim_product, on="product_id", how="left")
    kpis = kpi_summary(d)
    growth = period_growth(d, "revenue")

    by_product = d.groupby(["product_id", "product_name", "category_id"], as_index=False).agg(
        views=("views", "sum"), impressions=("product_impressions", "sum"), clicks=("product_clicks", "sum"),
        orders=("orders", "sum"), buyers=("buyers", "sum"), units=("units_sold", "sum"),
        gmv=("gmv", "sum"), revenue=("revenue", "sum"), refunds=("refunds", "sum"), commission=("commission", "sum"),
    )
    by_product["ctr"] = by_product.apply(lambda r: ratio(r, "clicks", "impressions"), axis=1)
    by_product["gpm"] = by_product.apply(lambda r: ratio(r, "gmv", "views", 1000), axis=1)
    by_product["click_to_order_rate"] = by_product.apply(lambda r: ratio(r, "orders", "clicks"), axis=1)
    by_product["refund_rate"] = by_product.apply(lambda r: ratio(r, "refunds", "gmv"), axis=1)
    by_product = by_product.sort_values("gmv", ascending=False)

    findings = []
    if len(by_product):
        top = by_product.iloc[0]
        findings.append({
            "finding": f"Top product by GMV is {top['product_name']}",
            "metric": "gmv", "value": float(top["gmv"]),
            "recommendation": "Prioritize content distribution and inventory for this product.",
        })
        high_refund = by_product[by_product["refund_rate"] > 0.15].sort_values("gmv", ascending=False)
        if len(high_refund):
            findings.append({
                "finding": f"{len(high_refund)} products have refund rate above 15%",
                "metric": "refund_rate", "value": float(high_refund["refund_rate"].max()),
                "recommendation": "Review product quality, sizing, and content claims for high-refund products.",
            })
        traffic_low = by_product[(by_product["ctr"] > by_product["ctr"].median()) & (by_product["click_to_order_rate"] < by_product["click_to_order_rate"].median())]
        if len(traffic_low):
            findings.append({
                "finding": f"{len(traffic_low)} products attract clicks but convert below median",
                "metric": "click_to_order_rate", "value": float(traffic_low["click_to_order_rate"].min()),
                "recommendation": "Inspect pricing, landing page, and offer clarity for these products.",
            })

    return {"kpis": kpis, "growth": growth, "by_product": by_product, "findings": findings}


def main() -> None:
    from src.warehouse.local_warehouse import build_warehouse

    csv_dir = ROOT / "data" / "synthetic" / "medium"
    con = build_warehouse(str(ROOT / "analytics.duckdb"), str(csv_dir))
    fact = con.execute("SELECT * FROM silver.fact_content_performance").df()
    dim_product = pd.read_csv(csv_dir / "dim_product.csv")
    res = analyze(fact, dim_product)
    out = ROOT / "projects" / "07-ecommerce-performance-analytics" / "outputs"
    out.mkdir(parents=True, exist_ok=True)
    res["by_product"].to_csv(out / "product_performance.csv", index=False)
    (out / "kpi_summary.json").write_text(json.dumps({"kpis": res["kpis"], "growth": res["growth"], "findings": res["findings"]}, indent=2, default=str))
    print(json.dumps({"kpis": res["kpis"], "growth": res["growth"]}, indent=2, default=str))
    print(f"products: {len(res['by_product'])}, findings: {len(res['findings'])}")


if __name__ == "__main__":
    main()
