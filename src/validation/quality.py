"""Data quality checks over the analytical warehouse (DuckDB)."""
from __future__ import annotations

import pandas as pd


CHECKS = {
    "row_count_positive": "SELECT COUNT(*) FROM silver.fact_content_performance",
    "null_content_ids": "SELECT COUNT(*) FROM silver.fact_content_performance WHERE content_id IS NULL OR content_id = ''",
    "duplicate_content_ids": "SELECT COUNT(*) - COUNT(DISTINCT content_id) FROM silver.fact_content_performance",
    "clicks_exceed_impressions": "SELECT COUNT(*) FROM silver.fact_content_performance WHERE CAST(product_clicks AS BIGINT) > CAST(product_impressions AS BIGINT)",
    "orders_exceed_clicks": "SELECT COUNT(*) FROM silver.fact_content_performance WHERE CAST(orders AS BIGINT) > CAST(product_clicks AS BIGINT)",
    "buyers_exceed_orders": "SELECT COUNT(*) FROM silver.fact_content_performance WHERE CAST(buyers AS BIGINT) > CAST(orders AS BIGINT)",
    "units_below_orders": "SELECT COUNT(*) FROM silver.fact_content_performance WHERE CAST(units_sold AS BIGINT) < CAST(orders AS BIGINT)",
    "refunds_exceed_gmv": "SELECT COUNT(*) FROM silver.fact_content_performance WHERE CAST(refunds AS BIGINT) > CAST(gmv AS BIGINT)",
    "completed_exceed_views": "SELECT COUNT(*) FROM silver.fact_content_performance WHERE CAST(completed_views AS BIGINT) > CAST(views AS BIGINT)",
    "negative_values": "SELECT COUNT(*) FROM silver.fact_content_performance WHERE CAST(gmv AS BIGINT) < 0 OR CAST(revenue AS BIGINT) < 0 OR CAST(views AS BIGINT) < 0",
    "orphan_content_fact": "SELECT COUNT(*) FROM silver.fact_content_performance f LEFT JOIN silver.dim_content c ON f.content_id = c.content_id WHERE c.content_id IS NULL",
    "orphan_product_dim": "SELECT COUNT(*) FROM silver.dim_content c LEFT JOIN read_csv_auto('data/synthetic/small/dim_product.csv') p ON c.product_id = p.product_id WHERE p.product_id IS NULL",
    "invalid_dates": "SELECT COUNT(*) FROM silver.fact_content_performance WHERE TRY_CAST(date AS DATE) IS NULL",
}


def run_quality_checks(con, csv_dir: str = "data/synthetic/small") -> pd.DataFrame:
    rows = []
    for name, sql in CHECKS.items():
        sql = sql.replace("data/synthetic/small", csv_dir)
        val = con.execute(sql).fetchone()[0]
        if name == "row_count_positive":
            passed = val > 0
            detail = f"{val} rows"
        else:
            passed = val == 0
            detail = f"{val} violations"
        rows.append({"check": name, "value": val, "passed": bool(passed), "detail": detail})
    return pd.DataFrame(rows)


def quality_report(df: pd.DataFrame) -> dict:
    return {
        "total_checks": int(len(df)),
        "passed": int(df["passed"].sum()),
        "failed": int((~df["passed"]).sum()),
        "status": "PASS" if bool(df["passed"].all()) else "FAIL",
    }
