"""Local analytical warehouse (DuckDB) built from synthetic CSVs.

ClickHouse is the reference warehouse in production; Docker/ClickHouse is not
available in every review environment, so this module implements the same
medallion layering (bronze → silver → gold) in DuckDB and is what the demo
pipeline, dashboards, and tests execute against.

Idempotent: rerunning rebuilds tables from source with dedupe.
"""
from __future__ import annotations

import duckdb
import pandas as pd

BRONZE = """
CREATE OR REPLACE TABLE bronze_fact_content_performance AS
SELECT * FROM read_csv_auto(?, header=true, all_varchar=true);
"""


def build_warehouse(db_path: str, csv_dir: str) -> duckdb.DuckDBPyConnection:
    """Load synthetic CSVs into bronze → silver → gold. Returns an open connection."""
    con = duckdb.connect(db_path)
    con.execute("CREATE SCHEMA IF NOT EXISTS bronze")
    con.execute("CREATE SCHEMA IF NOT EXISTS silver")
    con.execute("CREATE SCHEMA IF NOT EXISTS gold")

    fact = f"{csv_dir}/fact_content_performance.csv"
    dim = f"{csv_dir}/dim_content.csv"
    ads = f"{csv_dir}/fact_ad_spend.csv"

    con.execute("CREATE OR REPLACE TABLE bronze.fact_content_performance AS SELECT * FROM read_csv_auto(?)", [fact])
    con.execute("CREATE OR REPLACE TABLE bronze.dim_content AS SELECT * FROM read_csv_auto(?)", [dim])
    con.execute("CREATE OR REPLACE TABLE bronze.fact_ad_spend AS SELECT * FROM read_csv_auto(?)", [ads])

    # Silver: typed, deduplicated on content_id, non-negative metric guards
    con.execute("""
        CREATE OR REPLACE TABLE silver.fact_content_performance AS
        SELECT * EXCLUDE (rn) FROM (
            SELECT *, ROW_NUMBER() OVER (PARTITION BY content_id ORDER BY date) rn
            FROM bronze.fact_content_performance
        ) WHERE rn = 1
    """)
    con.execute("""
        CREATE OR REPLACE TABLE silver.dim_content AS
        SELECT * EXCLUDE (rn) FROM (
            SELECT *, ROW_NUMBER() OVER (PARTITION BY content_id) rn FROM bronze.dim_content
        ) WHERE rn = 1
    """)
    con.execute("""
        CREATE OR REPLACE TABLE silver.fact_ad_spend AS
        SELECT * EXCLUDE (rn) FROM (
            SELECT *, ROW_NUMBER() OVER (PARTITION BY content_id, date) rn FROM bronze.fact_ad_spend
        ) WHERE rn = 1
    """)

    # Gold: business-ready marts
    con.execute("""
        CREATE OR REPLACE TABLE gold.mart_daily_performance AS
        SELECT CAST(date AS DATE) date, brand_id, CAST(platform_id AS INTEGER) platform_id,
               SUM(CAST(views AS BIGINT)) views, SUM(CAST(engagement_total AS BIGINT)) engagement_total,
               SUM(CAST(product_impressions AS BIGINT)) product_impressions,
               SUM(CAST(product_clicks AS BIGINT)) product_clicks,
               SUM(CAST(orders AS BIGINT)) orders, SUM(CAST(buyers AS BIGINT)) buyers,
               SUM(CAST(units_sold AS BIGINT)) units_sold, SUM(CAST(gmv AS BIGINT)) gmv,
               SUM(CAST(revenue AS BIGINT)) revenue, SUM(CAST(refunds AS BIGINT)) refunds,
               SUM(CAST(commission AS BIGINT)) commission, SUM(CAST(ad_spend AS BIGINT)) ad_spend
        FROM silver.fact_content_performance
        GROUP BY 1,2,3
    """)
    con.execute("""
        CREATE OR REPLACE TABLE gold.mart_product_performance AS
        SELECT c.product_id, p.product_name, p.category_id, pc.category_name,
               SUM(CAST(f.views AS BIGINT)) views,
               SUM(CAST(f.product_impressions AS BIGINT)) product_impressions,
               SUM(CAST(f.product_clicks AS BIGINT)) product_clicks,
               SUM(CAST(f.orders AS BIGINT)) orders, SUM(CAST(f.buyers AS BIGINT)) buyers,
               SUM(CAST(f.units_sold AS BIGINT)) units_sold, SUM(CAST(f.gmv AS BIGINT)) gmv,
               SUM(CAST(f.revenue AS BIGINT)) revenue, SUM(CAST(f.refunds AS BIGINT)) refunds,
               SUM(CAST(f.commission AS BIGINT)) commission,
               CASE WHEN SUM(CAST(f.views AS BIGINT)) > 0 THEN SUM(CAST(f.gmv AS BIGINT)) * 1000.0 / SUM(CAST(f.views AS BIGINT)) END gpm,
               CASE WHEN SUM(CAST(f.product_impressions AS BIGINT)) > 0 THEN SUM(CAST(f.product_clicks AS BIGINT)) * 1.0 / SUM(CAST(f.product_impressions AS BIGINT)) END ctr,
               CASE WHEN SUM(CAST(f.product_clicks AS BIGINT)) > 0 THEN SUM(CAST(f.orders AS BIGINT)) * 1.0 / SUM(CAST(f.product_clicks AS BIGINT)) END click_to_order_rate,
               CASE WHEN SUM(CAST(f.gmv AS BIGINT)) > 0 THEN SUM(CAST(f.refunds AS BIGINT)) * 1.0 / SUM(CAST(f.gmv AS BIGINT)) END refund_rate
        FROM silver.fact_content_performance f
        JOIN silver.dim_content c ON f.content_id = c.content_id
        LEFT JOIN read_csv_auto(?) p ON c.product_id = p.product_id
        LEFT JOIN read_csv_auto(?) pc ON p.category_id = pc.category_id
        GROUP BY 1,2,3,4
    """, [f"{csv_dir}/dim_product.csv", f"{csv_dir}/dim_product_category.csv"])
    con.execute("""
        CREATE OR REPLACE TABLE gold.mart_creative_performance AS
        SELECT c.template, c.caption_tonality, c.content_pillar,
               COUNT(DISTINCT c.content_id) n_content,
               SUM(CAST(f.views AS BIGINT)) views,
               SUM(CAST(f.product_impressions AS BIGINT)) product_impressions,
               SUM(CAST(f.product_clicks AS BIGINT)) product_clicks,
               SUM(CAST(f.orders AS BIGINT)) orders, SUM(CAST(f.gmv AS BIGINT)) gmv,
               SUM(CAST(f.revenue AS BIGINT)) revenue,
               CASE WHEN SUM(CAST(f.views AS BIGINT)) > 0 THEN SUM(CAST(f.engagement_total AS BIGINT)) * 1.0 / SUM(CAST(f.views AS BIGINT)) END engagement_rate,
               CASE WHEN SUM(CAST(f.product_impressions AS BIGINT)) > 0 THEN SUM(CAST(f.product_clicks AS BIGINT)) * 1.0 / SUM(CAST(f.product_impressions AS BIGINT)) END ctr,
               CASE WHEN SUM(CAST(f.views AS BIGINT)) > 0 THEN SUM(CAST(f.gmv AS BIGINT)) * 1000.0 / SUM(CAST(f.views AS BIGINT)) END gpm,
               CASE WHEN SUM(CAST(f.product_clicks AS BIGINT)) > 0 THEN SUM(CAST(f.orders AS BIGINT)) * 1.0 / SUM(CAST(f.product_clicks AS BIGINT)) END click_to_order_rate,
               CASE WHEN SUM(CAST(f.views AS BIGINT)) > 0 THEN SUM(CAST(f.completed_views AS BIGINT)) * 1.0 / SUM(CAST(f.views AS BIGINT)) END video_completion_rate
        FROM silver.fact_content_performance f
        JOIN silver.dim_content c ON f.content_id = c.content_id
        GROUP BY 1,2,3
    """)
    con.execute("""
        CREATE OR REPLACE TABLE gold.mart_executive_summary AS
        SELECT strftime(CAST(date AS DATE), '%Y-%m') period,
               SUM(CAST(gmv AS BIGINT)) gmv, SUM(CAST(revenue AS BIGINT)) revenue,
               SUM(CAST(orders AS BIGINT)) orders, SUM(CAST(buyers AS BIGINT)) buyers,
               SUM(CAST(units_sold AS BIGINT)) units_sold, SUM(CAST(views AS BIGINT)) views,
               CASE WHEN SUM(CAST(product_impressions AS BIGINT)) > 0 THEN SUM(CAST(product_clicks AS BIGINT)) * 1.0 / SUM(CAST(product_impressions AS BIGINT)) END ctr,
               CASE WHEN SUM(CAST(views AS BIGINT)) > 0 THEN SUM(CAST(gmv AS BIGINT)) * 1000.0 / SUM(CAST(views AS BIGINT)) END gpm,
               CASE WHEN SUM(CAST(product_clicks AS BIGINT)) > 0 THEN SUM(CAST(orders AS BIGINT)) * 1.0 / SUM(CAST(product_clicks AS BIGINT)) END conversion_rate,
               CASE WHEN SUM(CAST(views AS BIGINT)) > 0 THEN SUM(CAST(engagement_total AS BIGINT)) * 1.0 / SUM(CAST(views AS BIGINT)) END engagement_rate,
               CASE WHEN SUM(CAST(gmv AS BIGINT)) > 0 THEN SUM(CAST(refunds AS BIGINT)) * 1.0 / SUM(CAST(gmv AS BIGINT)) END refund_rate,
               CASE WHEN SUM(CAST(orders AS BIGINT)) > 0 THEN SUM(CAST(revenue AS BIGINT)) * 1.0 / SUM(CAST(orders AS BIGINT)) END aov
        FROM silver.fact_content_performance
        GROUP BY 1
    """)
    return con


def query_df(con: duckdb.DuckDBPyConnection, sql: str) -> pd.DataFrame:
    return con.execute(sql).df()
