"""Shared helpers for Maleo social media analytics workflows."""
from __future__ import annotations

import re
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

TIMEZONE = "Asia/Jakarta"
TZ = ZoneInfo(TIMEZONE)


def first_non_null(*values):
    """Return first value that is not None, NaN, or empty string."""
    for value in values:
        if value is None:
            continue
        if isinstance(value, float) and np.isnan(value):
            continue
        if isinstance(value, str) and value.strip() == "":
            continue
        return value
    return None


def deep_get(dct, paths, default=None):
    """Safely get nested value from dict using a path tuple or list of path tuples."""
    if not isinstance(paths, (list, tuple)):
        paths = [paths]
    if paths and not isinstance(paths[0], (list, tuple)):
        paths = [paths]
    for path in paths:
        current = dct
        ok = True
        for key in path:
            if isinstance(current, dict) and key in current:
                current = current[key]
            else:
                ok = False
                break
        if ok and current is not None:
            return current
    return default


def to_numeric(value):
    if value is None:
        return np.nan
    try:
        return pd.to_numeric(value, errors="coerce")
    except Exception:
        return np.nan


def clean_text(text):
    if text is None:
        return ""
    return re.sub(r"\s+", " ", str(text)).strip()


def safe_div(num, den):
    """Divide, returning NaN when denominator is zero/NaN."""
    try:
        if den is None or pd.isna(den) or den == 0:
            return np.nan
        return num / den
    except Exception:
        return np.nan


def parse_publish_datetime(entry, timezone_name=TIMEZONE):
    """Parse common timestamp fields into local timezone (Asia/Jakarta)."""
    timestamp = first_non_null(
        entry.get("timestamp"),
        entry.get("release_timestamp"),
        entry.get("created_at"),
        entry.get("create_time"),
    )
    if timestamp is not None:
        try:
            return pd.to_datetime(timestamp, unit="s", utc=True).tz_convert(timezone_name)
        except Exception:
            pass

    upload_date = entry.get("upload_date")
    if upload_date:
        try:
            return pd.to_datetime(upload_date, format="%Y%m%d").tz_localize(timezone_name)
        except Exception:
            pass

    for key in ["date", "modified_date", "availability_date"]:
        val = entry.get(key)
        if val:
            ts = pd.to_datetime(val, errors="coerce")
            if pd.notna(ts):
                if ts.tzinfo is None:
                    return ts.tz_localize(timezone_name)
                return ts.tz_convert(timezone_name)
    return pd.NaT


def extract_hashtags(text, tags=None):
    hashtags = []
    if isinstance(tags, list):
        hashtags.extend([str(tag).strip("#") for tag in tags if str(tag).strip()])
    if text:
        hashtags.extend(re.findall(r"#([\w\d_]+)", text, flags=re.UNICODE))

    seen, unique = set(), []
    for tag in hashtags:
        tag_clean = tag.strip().lower()
        if tag_clean and tag_clean not in seen:
            seen.add(tag_clean)
            unique.append(tag_clean)
    return ", ".join(unique)


def categorize_kol_tier(followers):
    if followers is None or pd.isna(followers):
        return "Unknown"
    followers = int(followers)
    if followers < 10_000:
        return "Nano"
    if followers < 100_000:
        return "Micro"
    if followers < 1_000_000:
        return "Macro"
    return "Mega"


def wib_now_str():
    return datetime.now(TZ).strftime("%Y-%m-%d %H:%M:%S%z")


def utc_to_wib(ts):
    if ts is None:
        return None, None
    dt_utc = datetime.fromtimestamp(ts, timezone.utc)
    dt_wib = dt_utc.astimezone(TZ)
    return (
        dt_wib.strftime("%Y-%m-%d %H:%M:%S %Z"),
        dt_utc.strftime("%Y-%m-%d %H:%M:%S UTC"),
    )
