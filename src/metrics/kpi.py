"""Centralised KPI definitions and safe metric calculations.

Every metric has a definition, formula, denominator, unit, grain, and limitations.
All ratios use ratio-of-sums over a period or segment, never an average of averages.
"""
from __future__ import annotations

import pandas as pd

METRICS: dict[str, dict] = {
    "gmv": {
        "name": "GMV", "definition": "Gross merchandise value of attributable orders (before refunds)",
        "formula": "sum(gmv)", "numerator": "gmv", "denominator": None, "unit": "currency",
        "source": "fact_content_performance / fact_daily_performance", "grain": "content-day",
        "aggregation": "sum (additive)", "edge_cases": "negative or null values treated as invalid",
        "limitations": "attributed platform GMV; not equal to net revenue",
    },
    "revenue": {
        "name": "Revenue", "definition": "GMV net of refunds", "formula": "sum(gmv - refunds)",
        "numerator": "gmv - refunds", "denominator": None, "unit": "currency",
        "source": "fact_content_performance", "grain": "content-day", "aggregation": "sum (additive)",
        "edge_cases": "refunds cannot exceed gmv", "limitations": "platform-scoped; excludes off-platform sales",
    },
    "gpm": {
        "name": "GPM", "definition": "GMV per 1,000 eligible video views",
        "formula": "sum(gmv) / sum(views) * 1000", "numerator": "gmv", "denominator": "views",
        "unit": "currency per 1k views", "source": "fact_content_performance", "grain": "content-day",
        "aggregation": "ratio of sums", "edge_cases": "views = 0 -> null",
        "limitations": "denominator is video views, not product impressions",
    },
    "ctr": {
        "name": "Product CTR", "definition": "Product clicks divided by product impressions",
        "formula": "sum(product_clicks) / sum(product_impressions)", "numerator": "product_clicks",
        "denominator": "product_impressions", "unit": "ratio", "source": "fact_content_performance",
        "grain": "content-day", "aggregation": "ratio of sums", "edge_cases": "impressions = 0 -> null",
        "limitations": "distinct from video-level CTR",
    },
    "click_to_order_rate": {
        "name": "Click-to-Order Rate", "definition": "Orders divided by product clicks",
        "formula": "sum(orders) / sum(product_clicks)", "numerator": "orders", "denominator": "product_clicks",
        "unit": "ratio", "source": "fact_content_performance", "grain": "content-day",
        "aggregation": "ratio of sums", "edge_cases": "clicks = 0 -> null",
        "limitations": "aggregate ratio, not unique-user conversion",
    },
    "conversion_rate": {
        "name": "Conversion Rate (click-to-order proxy)", "definition": "Orders / product clicks",
        "formula": "sum(orders) / sum(product_clicks)", "numerator": "orders", "denominator": "product_clicks",
        "unit": "ratio", "source": "fact_content_performance", "grain": "content-day",
        "aggregation": "ratio of sums", "edge_cases": "clicks = 0 -> null",
        "limitations": "aggregate proxy; no event-level funnel",
    },
    "engagement_rate": {
        "name": "Engagement Rate (by views)", "definition": "Total engagement divided by views",
        "formula": "sum(engagement_total) / sum(views)", "numerator": "engagement_total",
        "denominator": "views", "unit": "ratio", "source": "fact_content_performance", "grain": "content-day",
        "aggregation": "ratio of sums", "edge_cases": "views = 0 -> null",
        "limitations": "platform engagement definitions differ",
    },
    "refund_rate": {
        "name": "Refund Rate", "definition": "Refunded value divided by GMV",
        "formula": "sum(refunds) / sum(gmv)", "numerator": "refunds", "denominator": "gmv",
        "unit": "ratio", "source": "fact_content_performance", "grain": "content-day",
        "aggregation": "ratio of sums", "edge_cases": "gmv = 0 -> null",
        "limitations": "value-based, not unit-based",
    },
    "aov": {
        "name": "Average Order Value", "definition": "Revenue divided by orders",
        "formula": "sum(revenue) / sum(orders)", "numerator": "revenue", "denominator": "orders",
        "unit": "currency", "source": "fact_content_performance", "grain": "content-day",
        "aggregation": "ratio of sums", "edge_cases": "orders = 0 -> null", "limitations": "net of refunds",
    },
    "commission_rate": {
        "name": "Commission Rate", "definition": "Estimated commission divided by revenue",
        "formula": "sum(commission) / sum(revenue)", "numerator": "commission", "denominator": "revenue",
        "unit": "ratio", "source": "fact_content_performance", "grain": "content-day",
        "aggregation": "ratio of sums", "edge_cases": "revenue = 0 -> null", "limitations": "estimated, synthetic",
    },
    "video_completion_rate": {
        "name": "Video Completion Rate", "definition": "Completed views divided by video views",
        "formula": "sum(completed_views) / sum(views)", "numerator": "completed_views", "denominator": "views",
        "unit": "ratio", "source": "fact_content_performance", "grain": "content-day",
        "aggregation": "ratio of sums", "edge_cases": "views = 0 -> null", "limitations": "platform completion definitions vary",
    },
    "roas": {
        "name": "ROAS", "definition": "Attributed revenue divided by advertising spend",
        "formula": "sum(revenue_paid) / sum(ad_spend)", "numerator": "revenue", "denominator": "ad_spend",
        "unit": "ratio", "source": "fact_ad_spend joined to paid content", "grain": "content-day",
        "aggregation": "ratio of sums", "edge_cases": "spend = 0 -> null",
        "limitations": "only available where a valid paid spend dataset exists",
    },
    "cpa": {
        "name": "CPA", "definition": "Advertising spend divided by attributed orders",
        "formula": "sum(ad_spend) / sum(orders)", "numerator": "ad_spend", "denominator": "orders",
        "unit": "currency", "source": "fact_ad_spend", "grain": "content-day", "aggregation": "ratio of sums",
        "edge_cases": "orders = 0 -> null", "limitations": "orders as acquisition proxy",
    },
    "cpc": {
        "name": "CPC", "definition": "Advertising spend divided by clicks",
        "formula": "sum(ad_spend) / sum(clicks)", "numerator": "ad_spend", "denominator": "clicks",
        "unit": "currency", "source": "fact_ad_spend", "grain": "content-day", "aggregation": "ratio of sums",
        "edge_cases": "clicks = 0 -> null", "limitations": "product clicks as click proxy",
    },
    "cpm": {
        "name": "CPM", "definition": "Advertising spend per 1,000 impressions",
        "formula": "sum(ad_spend) / sum(impressions) * 1000", "numerator": "ad_spend", "denominator": "impressions",
        "unit": "currency per 1k", "source": "fact_ad_spend", "grain": "content-day",
        "aggregation": "ratio of sums", "edge_cases": "impressions = 0 -> null", "limitations": "paid impressions only",
    },
}


def safe_div(num, den) -> float:
    """Return num/den or NaN when denominator is zero/NaN."""
    num = pd.to_numeric(pd.Series([num]), errors="coerce").iloc[0]
    den = pd.to_numeric(pd.Series([den]), errors="coerce").iloc[0]
    if pd.isna(num) or pd.isna(den) or den == 0:
        return float("nan")
    return float(num) / float(den)


def ratio(df, num: str, den: str, multiplier: float = 1.0) -> float:
    """Ratio of sums with safe division; null-safe over missing columns.

    Accepts a DataFrame or a Series (single row).
    """
    if df is None or len(df) == 0:
        return float("nan")
    if isinstance(df, pd.Series):
        if num not in df.index or den not in df.index:
            return float("nan")
        n = pd.to_numeric(df[num], errors="coerce")
        d = pd.to_numeric(df[den], errors="coerce")
    else:
        if num not in df.columns or den not in df.columns:
            return float("nan")
        n = pd.to_numeric(df[num], errors="coerce").fillna(0).sum()
        d = pd.to_numeric(df[den], errors="coerce").fillna(0).sum()
    if pd.isna(n) or pd.isna(d) or d == 0:
        return float("nan")
    return float(n) / float(d) * multiplier


def kpi_summary(df: pd.DataFrame) -> dict[str, float]:
    """Compute the standard KPI block for a fact slice."""
    return {
        "gmv": float(df["gmv"].sum()) if "gmv" in df else float("nan"),
        "revenue": float(df["revenue"].sum()) if "revenue" in df else float("nan"),
        "views": float(df["views"].sum()) if "views" in df else float("nan"),
        "orders": float(df["orders"].sum()) if "orders" in df else float("nan"),
        "buyers": float(df["buyers"].sum()) if "buyers" in df else float("nan"),
        "units_sold": float(df["units_sold"].sum()) if "units_sold" in df else float("nan"),
        "ctr": ratio(df, "product_clicks", "product_impressions"),
        "gpm": ratio(df, "gmv", "views", 1000.0),
        "conversion_rate": ratio(df, "orders", "product_clicks"),
        "engagement_rate": ratio(df, "engagement_total", "views"),
        "refund_rate": ratio(df, "refunds", "gmv"),
        "aov": ratio(df, "revenue", "orders"),
        "video_completion_rate": ratio(df, "completed_views", "views"),
    }


def period_growth(df: pd.DataFrame, metric: str = "revenue", date_col: str = "date") -> dict[str, float]:
    """Compare the latest 30 days against the previous 30 days."""
    if df is None or len(df) == 0:
        return {"current": float("nan"), "previous": float("nan"), "growth": float("nan")}
    d = df.copy()
    d[date_col] = pd.to_datetime(d[date_col])
    end = d[date_col].max()
    cur = d[d[date_col] > end - pd.Timedelta(days=30)]
    prev = d[(d[date_col] <= end - pd.Timedelta(days=30)) & (d[date_col] > end - pd.Timedelta(days=60))]
    c = float(cur[metric].sum()) if metric in cur else float("nan")
    p = float(prev[metric].sum()) if metric in prev else float("nan")
    g = (c - p) / p if p and not pd.isna(p) else float("nan")
    return {"current": c, "previous": p, "growth": g}
