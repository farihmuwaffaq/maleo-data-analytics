"""Deterministic synthetic datasets for demos and tests.

All handles, brands, and numbers are fictional. Do not replace with real client data
in this repository — keep real exports local and gitignored.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

BRANDS = [
    {"brand": "Brand A", "platform": "Instagram", "account_username": "brand_a_id"},
    {"brand": "Brand A", "platform": "TikTok", "account_username": "brand_a.id"},
    {"brand": "Brand B", "platform": "Instagram", "account_username": "brand_b_id"},
    {"brand": "Brand B", "platform": "TikTok", "account_username": "brand_b.id"},
    {"brand": "Competitor 1", "platform": "Instagram", "account_username": "competitor_1_id"},
    {"brand": "Competitor 1", "platform": "TikTok", "account_username": "competitor_1.id"},
    {"brand": "Competitor 2", "platform": "Instagram", "account_username": "competitor_2_id"},
    {"brand": "Competitor 2", "platform": "TikTok", "account_username": "competitor_2.id"},
]

PILLARS = ["Product Showcase", "UGC", "Recipe", "Promo", "Education"]
PHASES = ["Always On", "Teaser", "Launch", "Activity"]


def generate_content_performance(seed: int = 42, months: int = 3) -> pd.DataFrame:
    """Content-level performance rows for own brand + competitors (IG & TikTok)."""
    rng = np.random.default_rng(seed)
    start = pd.Timestamp("2026-01-01", tz="Asia/Jakarta")
    end = start + pd.DateOffset(months=months)
    rows = []
    for acct in BRANDS:
        n = 14 if acct["brand"].startswith("Brand") else 8
        followers = int(rng.integers(40_000, 900_000))
        for i in range(n):
            day_offset = int(rng.integers(0, int((end - start).total_seconds() // 86400)))
            dt = start + pd.Timedelta(days=day_offset, hours=int(rng.integers(7, 21)))
            if acct["platform"] == "Instagram":
                views = int(rng.lognormal(9.2, 0.8))
                likes = int(views * rng.uniform(0.03, 0.09))
                comments = int(likes * rng.uniform(0.02, 0.08))
                shares = int(likes * rng.uniform(0.05, 0.2))
                saves = int(likes * rng.uniform(0.1, 0.35))
                ctype = rng.choice(["reel", "carousel", "photo"])
            else:
                views = int(rng.lognormal(9.6, 0.9))
                likes = int(views * rng.uniform(0.04, 0.11))
                comments = int(likes * rng.uniform(0.02, 0.07))
                shares = int(likes * rng.uniform(0.08, 0.3))
                saves = int(likes * rng.uniform(0.02, 0.1))
                ctype = "video"
            engagement = likes + comments + shares + saves
            rows.append({
                "brand": acct["brand"],
                "platform": acct["platform"],
                "account_username": acct["account_username"],
                "content_id": f"{acct['account_username']}_{i:04d}",
                "content_url": f"https://example.com/{acct['account_username']}/{i}",
                "publish_date": dt.strftime("%Y-%m-%d"),
                "publish_datetime": dt.strftime("%Y-%m-%d %H:%M:%S%z"),
                "content_type": str(ctype),
                "caption": f"Sample {rng.choice(PILLARS)} content #{i}",
                "content_pillar": str(rng.choice(PILLARS)),
                "campaign_phase": str(rng.choice(PHASES)),
                "views": views,
                "likes": likes,
                "comments": comments,
                "shares": shares,
                "saves": saves,
                "engagement_total": engagement,
                "follower_count": followers,
                "er_by_followers": engagement / followers,
                "er_by_views": engagement / views if views else np.nan,
            })
    return pd.DataFrame(rows)


def generate_followers_history(seed: int = 7, days: int = 90) -> pd.DataFrame:
    """Daily follower snapshots for all brands/platforms."""
    rng = np.random.default_rng(seed)
    dates = pd.date_range("2026-01-01", periods=days, freq="D")
    rows = []
    for acct in BRANDS:
        base = int(rng.integers(40_000, 900_000))
        drift = rng.normal(120, 180)
        for d in dates:
            base = max(1000, int(base + drift + rng.normal(0, 60)))
            rows.append({
                "date": d.strftime("%Y-%m-%d"),
                "platform": acct["platform"],
                "username": acct["account_username"],
                "followers": base,
            })
    return pd.DataFrame(rows)


def generate_kol_links(seed: int = 11, n: int = 12) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rows = []
    for i in range(n):
        platform = "TikTok" if i % 2 == 0 else "Instagram"
        tier = str(rng.choice(["Nano", "Micro", "Macro", "Mega"]))
        phase = str(rng.choice(["Teaser", "Launch", "Always On"]))
        activation = str(rng.choice(["Event A", "Event B", "None"]))
        followers = {
            "Nano": int(rng.integers(2_000, 9_500)),
            "Micro": int(rng.integers(12_000, 90_000)),
            "Macro": int(rng.integers(120_000, 800_000)),
            "Mega": int(rng.integers(1_100_000, 3_000_000)),
        }[tier]
        views = int(rng.lognormal(9.5, 1.0))
        likes = int(views * rng.uniform(0.04, 0.1))
        comments = int(likes * rng.uniform(0.02, 0.08))
        shares = int(likes * rng.uniform(0.05, 0.2))
        saves = int(likes * rng.uniform(0.05, 0.2))
        rows.append({
            "campaign_name": "Campaign X",
            "phase": phase,
            "activation": activation,
            "platform": platform,
            "kol_name": f"Creator {i+1}",
            "username": f"creator_{i+1}",
            "tier": tier,
            "content_url": f"https://example.com/kol/{platform.lower()}/{i+1}",
            "content_label": str(rng.choice(["Hair Journey", "Full Regime", "PR Unboxing"])),
            "cost": int(rng.integers(500_000, 15_000_000)),
            "followers": followers,
            "views": views,
            "likes": likes,
            "comments": comments,
            "shares": shares,
            "saves": saves,
        })
    return pd.DataFrame(rows)


def generate_social_listening(seed: int = 21, n: int = 40) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    topics = ["Product quality", "Price", "Promo", "Recipe idea", "Customer service"]
    sentiments = ["Positive", "Neutral", "Negative"]
    rows = []
    for i in range(n):
        rows.append({
            "mention_id": f"m_{i:04d}",
            "date": (pd.Timestamp("2026-02-01") + pd.Timedelta(days=int(rng.integers(0, 28)))).strftime("%Y-%m-%d"),
            "platform": str(rng.choice(["X", "TikTok", "Instagram", "News"])),
            "brand_mention": str(rng.choice(["Brand A", "Brand B", "Competitor 1"])),
            "sentiment": str(rng.choice(sentiments, p=[0.45, 0.4, 0.15])),
            "topic": str(rng.choice(topics)),
            "text": f"Sample mention about {rng.choice(topics).lower()} #{i}",
            "is_noise": bool(rng.random() < 0.08),
        })
    return pd.DataFrame(rows)
