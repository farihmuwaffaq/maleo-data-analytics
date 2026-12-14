"""Social media scraping library: flatteners and per-platform helpers.

Live network calls are optional and require cookies/session when the platform
blocks anonymous access. Demo mode uses synthetic data from shared.synthetic.
"""
from __future__ import annotations

import json
import re
import time
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

from shared.python.helpers import (
    TIMEZONE,
    TZ,
    categorize_kol_tier,
    clean_text,
    deep_get,
    extract_hashtags,
    first_non_null,
    parse_publish_datetime,
    to_numeric,
    utc_to_wib,
    wib_now_str,
)

FINAL_COLUMNS = [
    "brand", "platform", "account_username", "channel_url",
    "content_id", "content_url", "publish_datetime", "publish_date",
    "content_type", "title", "caption", "description",
    "content_pillar", "campaign_flag", "campaign_match_basis", "campaign_keywords_found",
    "views", "likes", "comments", "shares", "saves", "reposts", "quotes",
    "engagement_total", "follower_count", "er_by_followers", "er_by_views",
    "duration_sec", "hashtags", "scrape_status", "scrape_notes",
]


def build_content_url(entry, account_username=None):
    url = first_non_null(entry.get("webpage_url"), entry.get("original_url"), entry.get("url"))
    if url and str(url).startswith("http"):
        return str(url)
    content_id = entry.get("id")
    if content_id and account_username:
        return f"https://www.tiktok.com/@{account_username}/video/{content_id}"
    return url


def classify_content_type(entry):
    webpage_url = str(entry.get("webpage_url") or entry.get("url") or "").lower()
    duration = entry.get("duration")
    ext = str(entry.get("ext") or "").lower()
    if "/photo/" in webpage_url or ext in {"jpg", "jpeg", "png", "webp"}:
        return "photo"
    if duration is not None and pd.notna(to_numeric(duration)):
        return "video"
    return "video"


def extract_follower_count(entry, profile_info=None):
    candidates = [
        entry.get("uploader_followers"),
        entry.get("channel_follower_count"),
        entry.get("follower_count"),
        entry.get("followers"),
        deep_get(entry, [("author", "follower_count"), ("uploader", "follower_count")]),
    ]
    if profile_info:
        candidates.extend([
            profile_info.get("uploader_followers"),
            profile_info.get("channel_follower_count"),
            profile_info.get("follower_count"),
            profile_info.get("followers"),
            deep_get(profile_info, [("author", "follower_count"), ("uploader", "follower_count")]),
        ])
    return to_numeric(first_non_null(*candidates))


def flatten_tiktok_entry(entry, account, profile_info=None, classifier=None):
    """Convert one yt-dlp TikTok metadata dict into a report-friendly row."""
    entry = entry or {}
    title = clean_text(first_non_null(entry.get("title"), entry.get("fulltitle")))
    caption = clean_text(first_non_null(entry.get("description"), entry.get("caption"), title))
    description = clean_text(first_non_null(entry.get("description"), caption, title))
    text_blob = " ".join([title, caption, description])

    publish_dt = parse_publish_datetime(entry)
    publish_datetime = "" if pd.isna(publish_dt) else publish_dt.strftime("%Y-%m-%d %H:%M:%S%z")
    publish_date = "" if pd.isna(publish_dt) else publish_dt.strftime("%Y-%m-%d")

    views = to_numeric(first_non_null(entry.get("view_count"), entry.get("play_count"), entry.get("views")))
    likes = to_numeric(first_non_null(entry.get("like_count"), entry.get("likes")))
    comments = to_numeric(first_non_null(entry.get("comment_count"), entry.get("comments")))
    shares = to_numeric(first_non_null(entry.get("share_count"), entry.get("shares")))
    reposts = to_numeric(first_non_null(entry.get("repost_count"), entry.get("reposts")))
    if pd.isna(shares) and pd.notna(reposts):
        shares = reposts
    saves = to_numeric(first_non_null(entry.get("save_count"), entry.get("collect_count"), entry.get("favorite_count")))
    quotes = to_numeric(first_non_null(entry.get("quote_count"), entry.get("quotes")))

    engagement_total = np.nansum([x if pd.notna(x) else 0 for x in [likes, comments, shares, saves, quotes]])
    follower_count = extract_follower_count(entry, profile_info=profile_info)

    er_by_followers = engagement_total / follower_count if pd.notna(follower_count) and follower_count > 0 else np.nan
    er_by_views = engagement_total / views if pd.notna(views) and views > 0 else np.nan

    if classifier:
        campaign_flag, content_pillar, match_basis, keywords_found = classifier(text_blob)
    else:
        campaign_flag, content_pillar, match_basis, keywords_found = "Need Review", "Need Review", "not_classified", ""

    return {
        "brand": account["brand"],
        "platform": account["platform"],
        "account_username": account["account_username"],
        "channel_url": account["channel_url"],
        "content_id": entry.get("id"),
        "content_url": build_content_url(entry, account_username=account["account_username"]),
        "publish_datetime": publish_datetime,
        "publish_date": publish_date,
        "content_type": classify_content_type(entry),
        "title": title,
        "caption": caption,
        "description": description,
        "content_pillar": content_pillar,
        "campaign_flag": campaign_flag,
        "campaign_match_basis": match_basis,
        "campaign_keywords_found": keywords_found,
        "views": views,
        "likes": likes,
        "comments": comments,
        "shares": shares,
        "saves": saves,
        "reposts": reposts,
        "quotes": quotes,
        "engagement_total": engagement_total,
        "follower_count": follower_count,
        "er_by_followers": er_by_followers,
        "er_by_views": er_by_views,
        "duration_sec": to_numeric(entry.get("duration")),
        "hashtags": extract_hashtags(text_blob, tags=entry.get("tags")),
        "scrape_status": "success",
        "scrape_notes": "",
    }


def clean_and_filter(df, start_local, end_local):
    """Fill missing columns, filter by publish window, dedupe, cast numerics."""
    if df.empty:
        return pd.DataFrame(columns=FINAL_COLUMNS), pd.DataFrame(columns=FINAL_COLUMNS)

    out = df.copy()
    for col in FINAL_COLUMNS:
        if col not in out.columns:
            out[col] = np.nan

    out["_publish_dt"] = pd.to_datetime(out["publish_datetime"], errors="coerce", utc=True)
    out["_publish_dt"] = out["_publish_dt"].dt.tz_convert(TIMEZONE)

    period_mask = (out["_publish_dt"] >= start_local) & (out["_publish_dt"] < end_local)
    unknown_date_mask = out["_publish_dt"].isna()
    validation_unknown_date = out.loc[unknown_date_mask].copy()
    out = out.loc[period_mask].copy()

    out = out.drop_duplicates(subset=["account_username", "content_id", "content_url"], keep="last")

    numeric_cols = [
        "views", "likes", "comments", "shares", "saves", "reposts", "quotes",
        "engagement_total", "follower_count", "er_by_followers", "er_by_views", "duration_sec",
    ]
    for col in numeric_cols:
        out[col] = pd.to_numeric(out[col], errors="coerce")

    out = out.sort_values(["account_username", "_publish_dt"], ascending=[True, False])
    out = out[FINAL_COLUMNS]
    return out, validation_unknown_date


def build_social_summary(df):
    """Return channel_summary, monthly_summary, top_contents."""
    if df.empty:
        return pd.DataFrame(), pd.DataFrame(), pd.DataFrame()

    src = df.copy()
    src["publish_month"] = pd.to_datetime(src["publish_date"], errors="coerce").dt.to_period("M").astype(str)

    channel_summary = (
        src.groupby(["brand", "account_username"], dropna=False)
        .agg(
            total_contents=("content_id", "count"),
            total_views=("views", "sum"),
            total_likes=("likes", "sum"),
            total_comments=("comments", "sum"),
            total_shares=("shares", "sum"),
            total_engagement=("engagement_total", "sum"),
            avg_views=("views", "mean"),
            median_views=("views", "median"),
            avg_engagement=("engagement_total", "mean"),
            median_engagement=("engagement_total", "median"),
            latest_follower_count=("follower_count", "max"),
        )
        .reset_index()
    )
    channel_summary["er_by_followers_total"] = np.where(
        channel_summary["latest_follower_count"] > 0,
        channel_summary["total_engagement"] / channel_summary["latest_follower_count"],
        np.nan,
    )
    channel_summary["er_by_views_total"] = np.where(
        channel_summary["total_views"] > 0,
        channel_summary["total_engagement"] / channel_summary["total_views"],
        np.nan,
    )

    monthly_summary = (
        src.groupby(["publish_month", "brand", "account_username"], dropna=False)
        .agg(
            total_contents=("content_id", "count"),
            total_views=("views", "sum"),
            total_engagement=("engagement_total", "sum"),
            avg_views=("views", "mean"),
            median_views=("views", "median"),
        )
        .reset_index()
        .sort_values(["publish_month", "brand", "account_username"])
    )

    top_contents = df.sort_values(["views", "engagement_total"], ascending=[False, False]).head(30)
    return channel_summary, monthly_summary, top_contents


def parse_publish_datetime_entry(entry):
    return parse_publish_datetime(entry)
