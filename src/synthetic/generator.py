"""Synthetic social-commerce dataset generator.

Independently generated, fictional data (no real brands, creators, products, or values).
Deterministic via seed. Scales: small (2k content rows), medium (30k), large (120k).

Business scenarios encoded deterministically per content row:
  high_engagement_low_sales, low_engagement_high_conversion, high_ctr_low_order,
  high_gmv_high_refund, high_views_low_clicks, strong_product_low_distribution,
  underperforming_creative, sudden_anomaly, seasonal_uplift, organic_vs_paid.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

BRANDS = [f"Brand {c}" for c in "ABCDEFGHIJ"]
PLATFORMS = ["TikTok", "Instagram", "YouTube", "Facebook", "X"]
CATEGORIES = [
    "Skincare", "Haircare", "Bodycare", "Cosmetics", "Fragrance",
    "Supplements", "Beverages", "Snacks", "Instant Food", "Dairy",
    "Home Cleaning", "Laundry", "Home Fragrance", "Fashion", "Footwear",
    "Accessories", "Gadgets", "Audio", "Pet Care", "Baby Care",
]
PILLARS = ["Product Showcase", "UGC", "Tutorial", "Review", "Promo", "Education", "Behind the Scenes"]
CONTENT_TYPES = ["video", "reel", "short", "live_clip", "photo"]
OBJECTIVES = ["Awareness", "Consideration", "Conversion", "Retention"]
FUNNEL = ["Awareness", "Consideration", "Conversion"]
TONALITY = ["Humorous", "Informative", "Emotional", "Urgent", "Calm", "Aspirational"]
TEMPLATES = ["Talking Head", "Demo", "Before-After", "Unboxing", "Sketch", "POV", "Testimonial"]
FOOTAGE = ["Close-up", "Wide", "Hands-only", "Face-led", "Product-only", "Lifestyle"]
SCENARIOS = [
    "normal", "high_engagement_low_sales", "low_engagement_high_conversion",
    "high_ctr_low_order", "high_gmv_high_refund", "high_views_low_clicks",
    "strong_product_low_distribution", "underperforming_creative",
    "sudden_anomaly", "seasonal_uplift", "organic_vs_paid",
]
SCALE_N = {"small": 2_000, "medium": 30_000, "large": 120_000}
START = pd.Timestamp("2025-01-01")


def _slug(text: str) -> str:
    return text.lower().replace(" ", "_")


def generate(scale: str = "medium", seed: int = 42) -> dict[str, pd.DataFrame]:
    n = SCALE_N[scale]
    rng = np.random.default_rng(seed)

    brands = pd.DataFrame({
        "brand_id": [f"B{i:02d}" for i in range(1, len(BRANDS) + 1)],
        "brand_name": BRANDS,
        "is_competitor": [i >= 7 for i in range(len(BRANDS))],
    })
    platforms = pd.DataFrame({"platform_id": range(1, 6), "platform": PLATFORMS})
    categories = pd.DataFrame({
        "category_id": [f"C{i:02d}" for i in range(1, len(CATEGORIES) + 1)],
        "category_name": CATEGORIES,
    })
    products = pd.DataFrame({
        "product_id": [f"P{i:03d}" for i in range(1, 101)],
        "product_name": [f"Product {i:03d}" for i in range(1, 101)],
        "category_id": rng.choice(categories["category_id"], 100),
        "unit_price": np.round(rng.uniform(35_000, 350_000, 100), -2),
    })
    creators = pd.DataFrame({
        "creator_id": [f"CR{i:03d}" for i in range(1, 101)],
        "creator_name": [f"Creator {i:03d}" for i in range(1, 101)],
        "tier": rng.choice(["Nano", "Micro", "Macro", "Mega"], 100, p=[0.4, 0.35, 0.2, 0.05]),
        "followers": rng.integers(2_000, 2_000_000, 100),
    })
    campaigns = pd.DataFrame({
        "campaign_id": [f"CMP{i:02d}" for i in range(1, 9)],
        "campaign_name": [f"Campaign {i:02d}" for i in range(1, 9)],
        "brand_id": [f"B{i:02d}" for i in range(1, 9)],
    })

    # --- content dimension -------------------------------------------------
    n_content = max(1, n // 3)
    content_ids = [f"V{i:06d}" for i in range(1, n_content + 1)]
    brand_id = rng.choice(brands["brand_id"], n_content)
    platform_id = rng.choice(platforms["platform_id"], n_content, p=[0.55, 0.25, 0.1, 0.07, 0.03])
    creator_id = rng.choice(creators["creator_id"], n_content)
    product_id = rng.choice(products["product_id"], n_content)
    campaign_id = rng.choice(campaigns["campaign_id"], n_content)
    day_offset = rng.integers(0, 365, n_content)
    publish_date = START + pd.to_timedelta(day_offset, unit="D")
    hour = rng.integers(0, 24, n_content)
    publish_dt = publish_date + pd.to_timedelta(hour, unit="h")
    is_paid = rng.random(n_content) < 0.3
    scenario = rng.choice(SCENARIOS, n_content, p=[0.55, 0.06, 0.05, 0.05, 0.05, 0.05, 0.04, 0.05, 0.02, 0.05, 0.03])

    content = pd.DataFrame({
        "content_id": content_ids,
        "brand_id": brand_id,
        "platform_id": platform_id,
        "creator_id": creator_id,
        "product_id": product_id,
        "campaign_id": campaign_id,
        "publish_date": publish_date.strftime("%Y-%m-%d"),
        "publish_hour": hour,
        "content_pillar": rng.choice(PILLARS, n_content),
        "content_type": rng.choice(CONTENT_TYPES, n_content, p=[0.5, 0.2, 0.15, 0.05, 0.1]),
        "content_objective": rng.choice(OBJECTIVES, n_content, p=[0.35, 0.3, 0.25, 0.1]),
        "content_category": rng.choice(["Homepage", "Dark Post", "Stitching", "Upload", "Live"], n_content),
        "is_paid": is_paid,
        "yellow_cart": rng.random(n_content) < 0.7,
        "gmv_max_status": rng.choice(["Delivering", "Authorization needed", "Not enrolled"], n_content, p=[0.5, 0.2, 0.3]),
        "funnel_stage": rng.choice(FUNNEL, n_content, p=[0.5, 0.3, 0.2]),
        "thumbnail_title": [f"Title {i % 50:02d}" for i in range(n_content)],
        "supers_category": rng.choice(["None", "Price", "Benefit", "CTA", "Social Proof"], n_content),
        "template": rng.choice(TEMPLATES, n_content),
        "caption_tonality": rng.choice(TONALITY, n_content),
        "footage_category": rng.choice(FOOTAGE, n_content),
        "creative_frames": rng.integers(3, 12, n_content),
        "supers_per_frame": np.round(rng.uniform(0, 2, n_content), 1),
        "video_duration_sec": np.clip(rng.lognormal(3.4, 0.7, n_content), 8, 180).round(0).astype(int),
        "scenario": scenario,
    })

    # --- performance fact --------------------------------------------------
    base_views = rng.lognormal(9.4, 0.9, n_content)
    seasonal = 1 + 0.25 * np.sin((day_offset / 365) * 2 * np.pi - 1.2)
    paid_lift = np.where(is_paid, rng.uniform(1.2, 2.2, n_content), 1.0)
    anomaly = np.where(scenario == "sudden_anomaly", rng.uniform(3.0, 6.0, n_content), 1.0)
    views = np.maximum(1, (base_views * seasonal * paid_lift * anomaly).astype(int))
    likes = (views * rng.uniform(0.02, 0.10, n_content)).astype(int)
    comments = (views * rng.uniform(0.001, 0.012, n_content)).astype(int)
    shares = (views * rng.uniform(0.001, 0.02, n_content)).astype(int)
    saves = (views * rng.uniform(0.002, 0.03, n_content)).astype(int)
    engagement = likes + comments + shares + saves
    engagement_rate = np.where(views > 0, engagement / views, 0.0)

    # Product exposure, clicks, orders, buyers, units, gmv, refunds, commission
    product_impressions = (views * rng.uniform(0.15, 0.6, n_content)).astype(int)
    ctr = rng.uniform(0.01, 0.12, n_content)
    ctr = np.where(scenario == "high_ctr_low_order", rng.uniform(0.12, 0.25, n_content), ctr)
    ctr = np.where(scenario == "high_views_low_clicks", rng.uniform(0.002, 0.01, n_content), ctr)
    ctr = np.where(scenario == "underperforming_creative", rng.uniform(0.001, 0.006, n_content), ctr)
    product_clicks = np.minimum(product_impressions, (product_impressions * ctr).astype(int))
    click_to_order = rng.uniform(0.02, 0.12, n_content)
    click_to_order = np.where(scenario == "high_ctr_low_order", rng.uniform(0.002, 0.01, n_content), click_to_order)
    click_to_order = np.where(scenario == "low_engagement_high_conversion", rng.uniform(0.15, 0.35, n_content), click_to_order)
    click_to_order = np.where(scenario == "high_engagement_low_sales", rng.uniform(0.001, 0.005, n_content), click_to_order)
    orders = (product_clicks * click_to_order).astype(int)
    buyers = np.minimum(orders, np.maximum(0, (orders * rng.uniform(0.7, 1.0, n_content)).astype(int)))
    units = orders + rng.binomial(orders, 0.15) if orders.sum() else orders
    price = products.set_index("product_id").loc[product_id, "unit_price"].to_numpy()
    gmv = units * price
    gmv = np.where(scenario == "high_gmv_high_refund", gmv * rng.uniform(1.5, 2.5, n_content), gmv).astype(int)
    refund_rate = rng.uniform(0.01, 0.06, n_content)
    refund_rate = np.where(scenario == "high_gmv_high_refund", rng.uniform(0.35, 0.6, n_content), refund_rate)
    refunds = (gmv * refund_rate).astype(int)
    revenue = gmv - refunds
    commission = (revenue * rng.uniform(0.02, 0.08, n_content)).astype(int)
    ad_spend = np.where(is_paid, (views * rng.uniform(8, 25, n_content)).astype(int), 0)

    perf = pd.DataFrame({
        "content_id": content_ids,
        "date": content["publish_date"].to_numpy(),
        "views": views,
        "likes": likes,
        "comments": comments,
        "shares": shares,
        "saves": saves,
        "engagement_total": engagement,
        "engagement_rate": engagement_rate,
        "video_duration_sec": content["video_duration_sec"].to_numpy(),
        "completed_views": np.minimum(views, (views * rng.uniform(0.2, 0.8, n_content)).astype(int)),
        "new_followers": (views * rng.uniform(0.0, 0.01, n_content)).astype(int),
        "watch_time_sec": (views * content["video_duration_sec"].to_numpy() * rng.uniform(0.2, 0.7, n_content)).astype(int),
        "product_impressions": product_impressions,
        "product_clicks": product_clicks,
        "orders": orders,
        "buyers": buyers,
        "units_sold": units,
        "gmv": gmv,
        "revenue": revenue,
        "refunds": refunds,
        "commission": commission,
        "ad_spend": ad_spend,
    })
    # Normalise ids back onto fact row for star schema loading
    perf.insert(1, "brand_id", content["brand_id"].to_numpy())
    perf.insert(2, "platform_id", content["platform_id"].to_numpy())
    perf.insert(3, "creator_id", content["creator_id"].to_numpy())
    perf.insert(4, "product_id", content["product_id"].to_numpy())
    perf.insert(5, "campaign_id", content["campaign_id"].to_numpy())
    perf["scenario"] = content["scenario"].to_numpy()

    # --- daily aggregate fact (derived, additive across content) ------------
    daily = perf.groupby(["date", "brand_id", "platform_id"], as_index=False).agg(
        views=("views", "sum"), engagement_total=("engagement_total", "sum"),
        product_impressions=("product_impressions", "sum"), product_clicks=("product_clicks", "sum"),
        orders=("orders", "sum"), buyers=("buyers", "sum"), units_sold=("units_sold", "sum"),
        gmv=("gmv", "sum"), revenue=("revenue", "sum"), refunds=("refunds", "sum"),
        commission=("commission", "sum"), ad_spend=("ad_spend", "sum"),
    )

    # --- advertising spend fact (paid rows only, separate grain) -----------
    ads = perf.loc[perf["ad_spend"] > 0, ["date", "brand_id", "platform_id", "content_id", "ad_spend", "product_impressions", "product_clicks"]].copy()
    ads = ads.rename(columns={"product_impressions": "impressions", "product_clicks": "clicks"})

    return {
        "dim_brand": brands,
        "dim_platform": platforms,
        "dim_product_category": categories,
        "dim_product": products,
        "dim_creator": creators,
        "dim_campaign": campaigns,
        "dim_content": content,
        "fact_content_performance": perf,
        "fact_daily_performance": daily,
        "fact_ad_spend": ads,
    }


def write_csvs(data: dict[str, pd.DataFrame], out_dir) -> None:
    from pathlib import Path

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    for name, df in data.items():
        df.to_csv(out / f"{name}.csv", index=False)
