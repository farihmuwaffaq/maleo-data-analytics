"""Shared analytical helpers for projects 07-09 (segment, funnel, creative scoring)."""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.metrics.kpi import ratio


def enrich(fact: pd.DataFrame, dim_content: pd.DataFrame, dim_product: pd.DataFrame,
           dim_brand: pd.DataFrame, dim_platform: pd.DataFrame) -> pd.DataFrame:
    """Join fact + dims without fan-out (all dims keyed 1:1 on their PK)."""
    d = fact.merge(dim_content.drop(columns=[c for c in ("video_duration_sec", "scenario") if c in dim_content.columns], errors="ignore"),
                   on=["content_id", "brand_id", "platform_id", "creator_id", "product_id", "campaign_id"], how="left")
    d = d.merge(dim_product[["product_id", "product_name", "category_id", "unit_price"]], on="product_id", how="left")
    d = d.merge(dim_brand[["brand_id", "brand_name", "is_competitor"]], on="brand_id", how="left")
    d = d.merge(dim_platform, on="platform_id", how="left")
    return d


def funnel_metrics(df: pd.DataFrame) -> dict[str, float]:
    """Aggregate funnel proxy: views → impressions → clicks → orders → GMV."""
    return {
        "views": float(df["views"].sum()),
        "product_impressions": float(df["product_impressions"].sum()),
        "product_clicks": float(df["product_clicks"].sum()),
        "orders": float(df["orders"].sum()),
        "gmv": float(df["gmv"].sum()),
        "impression_per_view": ratio(df, "product_impressions", "views"),
        "ctr": ratio(df, "product_clicks", "product_impressions"),
        "click_to_order_rate": ratio(df, "orders", "product_clicks"),
        "gmv_per_view": ratio(df, "gmv", "views"),
    }


def segment_by_medians(df: pd.DataFrame, metric_a: str = "views", metric_b: str = "click_to_order_rate") -> pd.DataFrame:
    """Tag each content row with High/Low on two metrics using global medians."""
    d = df.copy()
    a_med = d[metric_a].median()
    b_med = d[metric_b].median()
    d["seg_a"] = np.where(d[metric_a] >= a_med, "High", "Low")
    d["seg_b"] = np.where(d[metric_b] >= b_med, "High", "Low")
    d["segment"] = d["seg_a"] + " " + metric_a + " / " + d["seg_b"] + " " + metric_b
    return d


def content_funnel_table(fact: pd.DataFrame, dim_content: pd.DataFrame, dim_product: pd.DataFrame,
                         dim_brand: pd.DataFrame, dim_platform: pd.DataFrame) -> pd.DataFrame:
    d = enrich(fact, dim_content, dim_product, dim_brand, dim_platform)
    d["click_to_order_rate"] = np.where(d["product_clicks"] > 0, d["orders"] / d["product_clicks"], np.nan)
    d["ctr"] = np.where(d["product_impressions"] > 0, d["product_clicks"] / d["product_impressions"], np.nan)
    d["gpm"] = np.where(d["views"] > 0, d["gmv"] * 1000.0 / d["views"], np.nan)
    d["refund_rate"] = np.where(d["gmv"] > 0, d["refunds"] / d["gmv"], np.nan)
    d["engagement_rate_calc"] = np.where(d["views"] > 0, d["engagement_total"] / d["views"], np.nan)
    return d
