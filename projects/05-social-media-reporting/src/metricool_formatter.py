"""Metricool formatters: X/Twitter posts and Facebook posts+reels → master tables."""
from __future__ import annotations

import re

import numpy as np
import pandas as pd


def to_datetime_safe(s):
    return pd.to_datetime(s, errors="coerce")


def to_numeric_safe(s):
    return pd.to_numeric(s, errors="coerce")


def safe_div(num, den):
    den = den.replace(0, np.nan)
    return (num / den).fillna(0)


def ensure_cols(df, cols_defaults: dict):
    for c, d in cols_defaults.items():
        if c not in df.columns:
            df[c] = d
    return df


def dedupe_columns(df):
    return df.loc[:, ~df.columns.duplicated(keep="first")]


def extract_x_content_id(url_series: pd.Series) -> pd.Series:
    s = url_series.astype(str).fillna("")
    return s.str.extract(r"/status/(\d+)", expand=False)


def extract_fb_content_id(url_series: pd.Series) -> pd.Series:
    s = url_series.astype(str).fillna("")
    patterns = [
        r"/reel/(\d+)",
        r"/posts/(\d+)",
        r"story_fbid=(\d+)",
        r"fbid=(\d+)",
        r"/videos/(\d+)",
        r"/permalink/(\d+)",
    ]
    out = pd.Series([np.nan] * len(s), index=s.index, dtype="object")
    for pat in patterns:
        m = s.str.extract(pat, expand=False)
        out = out.fillna(m)
    return out


def format_x_metricool(df: pd.DataFrame) -> pd.DataFrame:
    """Format Metricool X/Twitter CSV export into master table with thread grouping."""
    df = dedupe_columns(df.copy())
    df = df.rename(columns={
        "URL": "Link",
        "Text": "Caption",
        "Timestamp": "publish_time",
        "Impressions (Organic)": "Organic Impressions",
        "Impressions (Paid)": "Paid Impressions",
        "Favorites (Organic)": "Like_Organic",
        "Favorites (Paid)": "Like_Paid",
        "Retweets (Organic)": "retweet_Organic",
        "Retweets (Paid)": "retweet_Paid",
        "Replies (Organic)": "reply_Organic",
        "Replies (Paid)": "reply_Paid",
        "Quotes": "Thread",
        "Profile Clicks (Organic)": "Profile_Organic",
        "Profile Clicks (Paid)": "Profile_Paid",
    })
    df = ensure_cols(df, {
        "Link": "", "Caption": "", "publish_time": np.nan,
        "Organic Impressions": 0, "Paid Impressions": 0,
        "Like_Organic": 0, "Like_Paid": 0, "retweet_Organic": 0, "retweet_Paid": 0,
        "reply_Organic": 0, "reply_Paid": 0, "Thread": 0,
        "Profile_Organic": 0, "Profile_Paid": 0,
    })
    df["content_id"] = extract_x_content_id(df["Link"])
    df["publish_time"] = to_datetime_safe(df["publish_time"])

    numeric_cols = [
        "Organic Impressions", "Paid Impressions", "Like_Organic", "Like_Paid",
        "retweet_Organic", "retweet_Paid", "reply_Organic", "reply_Paid",
        "Thread", "Profile_Organic", "Profile_Paid",
    ]
    for c in numeric_cols:
        df[c] = to_numeric_safe(df[c]).fillna(0)

    df["Like"] = df["Like_Organic"] + df["Like_Paid"]
    df["retweet"] = df["retweet_Organic"] + df["retweet_Paid"]
    df["reply"] = df["reply_Organic"] + df["reply_Paid"]
    df["Profile Visits"] = df["Profile_Organic"] + df["Profile_Paid"]
    df["Organic Reach"] = 0
    df["Paid Reach"] = 0
    df["Total Impressions"] = df["Organic Impressions"] + df["Paid Impressions"]
    df["Total Engagement/Interactions"] = df["Like"] + df["retweet"] + df["reply"] + df["Thread"]

    df["Date"] = df["publish_time"].dt.strftime("%Y-%m-%d %H:%M")
    df["month"] = df["publish_time"].dt.strftime("%b")
    df["Date and Year"] = df["publish_time"].dt.strftime("%b %Y")

    sum_cols = [
        "Like", "retweet", "reply", "Thread", "Organic Impressions", "Paid Impressions",
        "Total Impressions", "Organic Reach", "Paid Reach", "Profile Visits",
        "Total Engagement/Interactions",
    ]
    agg = {c: "sum" for c in sum_cols}
    agg.update({"Date and Year": "first", "month": "first", "publish_time": "first"})
    agg["Link"] = lambda x: " | ".join(x.dropna().astype(str))
    agg["Caption"] = lambda x: " | ".join(x.dropna().astype(str))
    agg["content_id"] = lambda x: " | ".join(x.dropna().astype(str))

    grouped = df.groupby("Date", as_index=False).agg(agg)
    grouped["Total Reach"] = grouped["Organic Reach"] + grouped["Paid Reach"]
    grouped["ER"] = safe_div(grouped["Total Engagement/Interactions"], grouped["Total Reach"])
    grouped["Campaign"] = ""
    grouped["Type Content"] = ""
    grouped["Pillar"] = ""
    grouped["Product"] = ""

    final_cols = [
        "Date and Year", "month", "Date", "content_id", "Link", "Caption",
        "Like", "retweet", "reply", "Thread", "ER", "Organic Reach", "Organic Impressions",
        "Paid Reach", "Paid Impressions", "Total Impressions", "Total Reach",
        "Total Engagement/Interactions", "Profile Visits", "Campaign", "Type Content",
        "Pillar", "Product",
    ]
    grouped = ensure_cols(grouped, {c: np.nan for c in final_cols})
    grouped = dedupe_columns(grouped)
    return grouped[final_cols].sort_values("Date", ascending=True)


def standardize_fb_posts(df: pd.DataFrame) -> pd.DataFrame:
    df = df.rename(columns={
        "Image": "thumbnail_url", "PostLink": "content_url", "Content": "content_text",
        "Type": "post_type", "Date": "published_at",
        "Reactions": "likes", "Comments": "comments", "Shared": "shares",
        "Clicks": "clicks", "LinkClicks": "link_clicks",
        "Impressions": "impressions_total", "Reach": "reach_total",
        "VideoViews": "video_views_total", "VideoTimeWatched": "watch_time_seconds_total",
        "Engagement": "engagement_rate", "Spent": "spent",
    })
    df["content_format"] = "post"
    df["published_at"] = to_datetime_safe(df.get("published_at"))
    df["content_id"] = extract_fb_content_id(df.get("content_url", pd.Series([], dtype=str)))
    numeric_cols = [
        "likes", "comments", "shares", "clicks", "link_clicks", "impressions_total",
        "reach_total", "video_views_total", "watch_time_seconds_total", "engagement_rate", "spent",
    ]
    for c in numeric_cols:
        if c in df.columns:
            df[c] = to_numeric_safe(df[c]).fillna(0)
    df = ensure_cols(df, {"avg_time_watched_seconds": np.nan})
    df["total_engagement"] = df.get("likes", 0) + df.get("comments", 0) + df.get("shares", 0)
    return df


def standardize_fb_reels(df: pd.DataFrame) -> pd.DataFrame:
    df = df.rename(columns={
        "Thumbnail URL": "thumbnail_url", "Reel Link": "content_url", "Content": "content_text",
        "Date": "published_at", "Video Views": "video_views_total", "Reach": "reach_total",
        "Likes": "likes", "Comments": "comments",
        "Video View time (Seconds)": "watch_time_seconds_total",
        "Avg. time watched (Seconds)": "avg_time_watched_seconds",
        "Engagement": "engagement_rate",
    })
    df["content_format"] = "reels"
    df["post_type"] = "reels"
    df["published_at"] = to_datetime_safe(df.get("published_at"))
    df["content_id"] = extract_fb_content_id(df.get("content_url", pd.Series([], dtype=str)))
    numeric_cols = [
        "video_views_total", "reach_total", "likes", "comments",
        "watch_time_seconds_total", "avg_time_watched_seconds", "engagement_rate",
    ]
    for c in numeric_cols:
        if c in df.columns:
            df[c] = to_numeric_safe(df[c]).fillna(0)
    df = ensure_cols(df, {
        "shares": 0, "clicks": 0, "link_clicks": 0,
        "impressions_total": np.nan, "spent": np.nan,
    })
    df["total_engagement"] = df.get("likes", 0) + df.get("comments", 0) + df.get("shares", 0)
    return df


def combine_fb_posts_reels(posts_raw: pd.DataFrame, reels_raw: pd.DataFrame) -> pd.DataFrame:
    posts = standardize_fb_posts(posts_raw)
    reels = standardize_fb_reels(reels_raw)
    final_cols = [
        "published_at", "content_id", "content_url", "thumbnail_url", "content_text",
        "impressions_total", "reach_total", "video_views_total", "watch_time_seconds_total",
        "avg_time_watched_seconds", "likes", "comments", "shares", "total_engagement",
        "engagement_rate", "clicks", "link_clicks", "spent", "content_format", "post_type",
    ]
    posts = ensure_cols(posts, {c: np.nan for c in final_cols})
    reels = ensure_cols(reels, {c: np.nan for c in final_cols})
    combined = pd.concat([posts[final_cols], reels[final_cols]], ignore_index=True)
    combined = combined.sort_values(["published_at", "content_format"], ascending=[True, True])
    combined["impressions_total"] = np.where(
        (combined["impressions_total"].isna()) | (combined["impressions_total"] == 0),
        combined["video_views_total"],
        combined["impressions_total"],
    )
    return combined
