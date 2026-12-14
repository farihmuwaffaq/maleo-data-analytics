"""KOL campaign metrics and summary builders."""
from __future__ import annotations

import re

import numpy as np
import pandas as pd


def detect_platform(url: str) -> str:
    u = str(url or "").lower()
    if "tiktok.com" in u:
        return "TikTok"
    if "instagram.com" in u:
        return "Instagram"
    if "youtube.com" in u or "youtu.be" in u:
        return "YouTube"
    if "x.com" in u or "twitter.com" in u:
        return "X"
    return "Unknown"


def extract_username(url: str) -> str:
    u = str(url or "")
    patterns = [
        r"tiktok\.com/@([^/?#]+)",
        r"instagram\.com/(?:p|reel|reels|tv)/([^/?#]+)",
        r"(?:x|twitter)\.com/([^/?#]+)",
        r"youtube\.com/@([^/?#]+)",
    ]
    for pat in patterns:
        m = re.search(pat, u)
        if m:
            return m.group(1)
    return ""


def normalize_input(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    required = ["campaign_name", "phase", "content_url"]
    for col in required:
        if col not in out.columns:
            raise ValueError(f"Missing required input column: {col}")
    for col in ["activation", "platform", "kol_name", "username", "tier", "content_label", "boosting_status", "notes"]:
        if col not in out.columns:
            out[col] = ""
    if "cost" not in out.columns:
        out["cost"] = np.nan
    out["platform"] = [
        p if p else detect_platform(u) for p, u in zip(out["platform"].astype(str), out["content_url"])
    ]
    out["username"] = [
        u if u else extract_username(url) for u, url in zip(out["username"].astype(str), out["content_url"])
    ]
    out["cost"] = pd.to_numeric(out["cost"], errors="coerce")
    return out


def add_metrics(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    eng_cols = ["likes", "comments", "shares", "saves"]
    for c in eng_cols + ["views"]:
        if c not in out.columns:
            out[c] = 0
        out[c] = pd.to_numeric(out[c], errors="coerce").fillna(0)
    out["engagement_total"] = out[eng_cols].sum(axis=1)
    out["er_by_views"] = np.where(out["views"] > 0, out["engagement_total"] / out["views"], np.nan)
    out["cpv"] = np.where(out["views"] > 0, out["cost"] / out["views"], np.nan)
    out["cpe"] = np.where(out["engagement_total"] > 0, out["cost"] / out["engagement_total"], np.nan)
    return out


def summarize(df: pd.DataFrame, by: str) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame()
    grouped = df.groupby(by, dropna=False).agg(
        total_kol=("kol_name", "nunique"),
        total_posts=("content_url", "count"),
        total_views=("views", "sum"),
        total_engagement=("engagement_total", "sum"),
        avg_views=("views", "mean"),
        avg_er_by_views=("er_by_views", "mean"),
        total_cost=("cost", "sum"),
        avg_cpv=("cpv", "mean"),
        avg_cpe=("cpe", "mean"),
    ).reset_index()
    grouped["er_by_views_total"] = np.where(
        grouped["total_views"] > 0, grouped["total_engagement"] / grouped["total_views"], np.nan
    )
    grouped["cpv_total"] = np.where(
        grouped["total_views"] > 0, grouped["total_cost"] / grouped["total_views"], np.nan
    )
    grouped["cpe_total"] = np.where(
        grouped["total_engagement"] > 0, grouped["total_cost"] / grouped["total_engagement"], np.nan
    )
    return grouped.sort_values("total_views", ascending=False)


def build_kol_report(df: pd.DataFrame) -> dict:
    """Return all sheets for a KOL campaign workbook."""
    raw = add_metrics(normalize_input(df))
    sheets = {
        "raw_scrape": raw,
        "summary_by_phase": summarize(raw, "phase"),
        "summary_by_activation": summarize(raw, "activation"),
        "summary_by_tier": summarize(raw, "tier"),
        "summary_by_platform": summarize(raw, "platform"),
        "top_content_by_views": raw.sort_values("views", ascending=False).head(10),
        "top_content_by_er": raw.sort_values("er_by_views", ascending=False).head(10),
        "least_content_by_views": raw.sort_values("views", ascending=True).head(10),
        "least_content_by_er": raw.sort_values("er_by_views", ascending=True).head(10),
    }
    sheets["deck_ready_kpi"] = pd.DataFrame([{
        "total_kol": raw["kol_name"].nunique(),
        "total_posts": len(raw),
        "total_views": raw["views"].sum(),
        "total_engagement": raw["engagement_total"].sum(),
        "avg_er_by_views": raw["er_by_views"].mean(),
        "total_cost": raw["cost"].sum(),
        "overall_cpv": raw["cost"].sum() / raw["views"].sum() if raw["views"].sum() > 0 else np.nan,
        "overall_cpe": raw["cost"].sum() / raw["engagement_total"].sum() if raw["engagement_total"].sum() > 0 else np.nan,
    }])
    return sheets
