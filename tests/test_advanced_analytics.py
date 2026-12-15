"""Tests for synthetic generator, metrics, warehouse, analytics, and insights."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.metrics.kpi import METRICS, kpi_summary, period_growth, ratio, safe_div  # noqa: E402
from src.synthetic.generator import SCENARIOS, generate  # noqa: E402
from src.transformation.analytics import enrich, funnel_metrics, segment_by_medians  # noqa: E402
from src.validation.quality import CHECKS, quality_report, run_quality_checks  # noqa: E402


@pytest.fixture(scope="module")
def small():
    return generate("small", 42)


def test_scale_and_dimensions(small):
    assert set(small) >= {"dim_brand", "dim_platform", "dim_product", "dim_creator", "dim_content", "fact_content_performance", "fact_daily_performance", "fact_ad_spend"}
    assert len(small["dim_brand"]) == 10
    assert len(small["dim_platform"]) == 5
    assert len(small["dim_product_category"]) == 20
    assert len(small["dim_product"]) == 100
    assert len(small["dim_creator"]) == 100
    fact = small["fact_content_performance"]
    assert len(fact) == 666
    dates = pd.to_datetime(fact["date"])
    assert (dates.max() - dates.min()).days >= 360


def test_reproducible(small):
    again = generate("small", 42)
    pd.testing.assert_frame_equal(small["fact_content_performance"], again["fact_content_performance"])


def test_metric_invariants(small):
    f = small["fact_content_performance"]
    assert (f["product_clicks"] <= f["product_impressions"]).all()
    assert (f["orders"] <= f["product_clicks"]).all()
    assert (f["buyers"] <= f["orders"]).all()
    assert (f["units_sold"] >= f["orders"]).all()
    assert (f["completed_views"] <= f["views"]).all()
    assert (f["refunds"] <= f["gmv"]).all()
    assert (f["revenue"] == f["gmv"] - f["refunds"]).all()
    assert (f["engagement_total"] == f["likes"] + f["comments"] + f["shares"] + f["saves"]).all()
    assert (f["ad_spend"] > 0).sum() == len(small["fact_ad_spend"])


def test_scenarios_present(small):
    assert set(small["fact_content_performance"]["scenario"]) <= set(SCENARIOS)
    assert len(set(small["fact_content_performance"]["scenario"])) >= 8


def test_no_paid_double_count_in_daily(small):
    daily = small["fact_daily_performance"]
    fact = small["fact_content_performance"]
    assert daily["gmv"].sum() == fact["gmv"].sum()
    assert daily["views"].sum() == fact["views"].sum()


def test_daily_is_additive_and_not_duplicated(small):
    fact = small["fact_content_performance"]
    daily = small["fact_daily_performance"]
    grp = fact.groupby(["date", "brand_id", "platform_id"], as_index=False)["gmv"].sum()
    merged = grp.merge(daily, on=["date", "brand_id", "platform_id"], suffixes=("", "_d"))
    assert len(merged) == len(grp)
    assert np.allclose(merged["gmv"], merged["gmv_d"])


def test_ratio_and_safe_div_edge_cases():
    assert safe_div(10, 0) != safe_div(10, 0)  # NaN
    assert safe_div(10, 2) == 5
    assert safe_div(None, 2) != safe_div(None, 2)
    df = pd.DataFrame({"a": [0, 0], "b": [0, 0]})
    assert np.isnan(ratio(df, "a", "b"))
    assert np.isnan(ratio(df, "missing", "b"))
    assert np.isnan(ratio(None, "a", "b"))
    assert np.isnan(ratio(df.iloc[0], "a", "b"))


def test_kpi_summary_empty_and_null():
    empty = kpi_summary(pd.DataFrame({"gmv": [], "views": []}))
    assert empty["gmv"] == 0 and np.isnan(empty["ctr"])
    df = pd.DataFrame({"gmv": [100, np.nan], "revenue": [90, np.nan], "views": [0, 0], "orders": [0, 0], "product_clicks": [0, 0],
                       "product_impressions": [0, 0], "buyers": [0, 0], "units_sold": [0, 0], "engagement_total": [0, 0],
                       "refunds": [0, 0], "completed_views": [0, 0]})
    k = kpi_summary(df)
    assert k["gmv"] == 100
    assert np.isnan(k["ctr"]) and np.isnan(k["gpm"])


def test_metric_catalogue_complete():
    required = {"gmv", "revenue", "gpm", "ctr", "click_to_order_rate", "conversion_rate", "engagement_rate", "refund_rate",
                "aov", "commission_rate", "video_completion_rate", "roas", "cpa", "cpc", "cpm"}
    assert required <= set(METRICS)
    for key, meta in METRICS.items():
        assert {"name", "definition", "formula", "numerator", "denominator", "unit", "source", "grain", "aggregation", "edge_cases", "limitations"} <= set(meta), key


def test_period_growth_empty():
    g = period_growth(pd.DataFrame({"date": [], "revenue": []}))
    assert all(np.isnan(v) for v in g.values())


def test_warehouse_and_quality(tmp_path, small):
    from src.synthetic.generator import write_csvs
    from src.warehouse.local_warehouse import build_warehouse

    csv_dir = tmp_path / "csv"
    write_csvs(small, csv_dir)
    con = build_warehouse(str(tmp_path / "t.duckdb"), str(csv_dir))
    assert con.execute("SELECT COUNT(*) FROM silver.fact_content_performance").fetchone()[0] == len(small["fact_content_performance"])
    assert con.execute("SELECT COUNT(*) FROM gold.mart_product_performance").fetchone()[0] == 100
    q = run_quality_checks(con, str(csv_dir))
    rep = quality_report(q)
    assert rep["status"] == "PASS", q[~q["passed"]].to_dict("records")
    # idempotent rebuild
    build_warehouse(str(tmp_path / "t.duckdb"), str(csv_dir))
    con2 = build_warehouse(str(tmp_path / "t.duckdb"), str(csv_dir))
    assert con2.execute("SELECT COUNT(*) FROM silver.fact_content_performance").fetchone()[0] == len(small["fact_content_performance"])


def test_enrich_no_fanout(small):
    d = enrich(small["fact_content_performance"], small["dim_content"], small["dim_product"], small["dim_brand"], small["dim_platform"])
    assert len(d) == len(small["fact_content_performance"])
    assert d["gmv"].sum() == small["fact_content_performance"]["gmv"].sum()


def test_segment_by_medians(small):
    s = segment_by_medians(small["fact_content_performance"], "views", "orders")
    assert set(s["seg_a"]) == {"High", "Low"}
    assert len(s) == len(small["fact_content_performance"])


def test_projects_07_08_09(small):
    import importlib.util

    def load(rel):
        spec = importlib.util.spec_from_file_location(Path(rel).stem, ROOT / rel)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m

    fact, dims = small["fact_content_performance"], small
    r07 = load("projects/07-ecommerce-performance-analytics/src/analysis.py").analyze(fact, dims["dim_product"])
    assert r07["kpis"]["gmv"] == fact["gmv"].sum()
    assert 0 <= r07["kpis"]["ctr"] <= 1 and r07["kpis"]["refund_rate"] >= 0
    assert len(r07["by_product"]) == 100

    r08 = load("projects/08-creative-content-intelligence/src/analysis.py").analyze(fact, dims["dim_content"], dims["dim_product"], dims["dim_brand"], dims["dim_platform"])
    assert len(r08["tables"]["by_pillar"]) >= 5
    assert r08["correlation"].shape[0] == r08["correlation"].shape[1]

    r09 = load("projects/09-marketing-funnel-analytics/src/analysis.py").analyze(fact, dims["dim_content"], dims["dim_product"], dims["dim_brand"], dims["dim_platform"])
    assert r09["overall"]["orders"] == fact["orders"].sum()
    assert 0 <= r09["overall"]["ctr"] <= 1
    assert r09["overall"]["product_impressions"] <= r09["overall"]["views"] or r09["overall"]["impression_per_view"] > 1


def test_insight_generation(small):
    from automation.insights.generate_insights import format_chat_card, generate_daily_insight, optional_llm_rewrite

    fact = small["fact_content_performance"]
    r07 = {"by_product": pd.DataFrame({"product_name": ["x"], "click_to_order_rate": [0.01]})}
    r09 = {"overall": funnel_metrics(fact)}
    insight = generate_daily_insight(fact, r07, r09)
    assert insight["schema"] == "maleo.daily_kpi_insight/1.0"
    assert "reporting_period" in insight and "metrics" in insight and "recommendations" in insight
    card = format_chat_card(insight)
    assert card["msg_type"] == "interactive"
    out = optional_llm_rewrite(dict(insight))
    assert out["ai_layer"]["used"] is False


def test_quality_detects_violations(tmp_path):
    import duckdb

    con = duckdb.connect()
    con.execute("CREATE SCHEMA silver")
    con.execute("""CREATE TABLE silver.fact_content_performance AS SELECT * FROM (VALUES
        ('v1', 'B01', 1, 'CR1', 'P1', 'CMP1', '2025-01-01', 100, 10, 1, 1, 2, 14, 20, 30, 50, 5, 100, 40, 50, 10, 20, 30, 1000, 900, 50, 30, 0),
        ('v1', 'B01', 1, 'CR1', 'P1', 'CMP1', '2025-01-01', 100, 10, 1, 1, 2, 14, 20, 30, 500, 5, 100, 40, 50, 10, 20, 30, 1000, 900, 2000, 30, 0)
    ) AS t(content_id, brand_id, platform_id, creator_id, product_id, campaign_id, date, views, likes, comments, shares, saves, engagement_total, engagement_rate, video_duration_sec, completed_views, new_followers, watch_time_sec, product_impressions, product_clicks, orders, buyers, units_sold, gmv, revenue, refunds, commission, ad_spend)""")
    con.execute("CREATE TABLE silver.dim_content AS SELECT 'v1' content_id, 'P1' product_id")
    con.execute("CREATE TABLE dim_product AS SELECT 'P1' product_id")
    import src.validation.quality as q
    orig = q.CHECKS["orphan_product_dim"]
    q.CHECKS["orphan_product_dim"] = "SELECT COUNT(*) FROM silver.dim_content c LEFT JOIN dim_product p ON c.product_id = p.product_id WHERE p.product_id IS NULL"
    try:
        res = run_quality_checks(con, str(tmp_path))
    finally:
        q.CHECKS["orphan_product_dim"] = orig
    bad = set(res[~res["passed"]]["check"])
    assert {"duplicate_content_ids", "refunds_exceed_gmv", "completed_exceed_views"} <= bad
    assert quality_report(res)["status"] == "FAIL"
