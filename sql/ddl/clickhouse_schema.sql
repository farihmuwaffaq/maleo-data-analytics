-- ClickHouse analytical warehouse DDL — Medallion layers (bronze/silver/gold).
-- Synthetic data only. Idempotent: CREATE ... IF NOT EXISTS.

CREATE DATABASE IF NOT EXISTS maleo_bronze;
CREATE DATABASE IF NOT EXISTS maleo_silver;
CREATE DATABASE IF NOT EXISTS maleo_gold;

-- ---------- BRONZE: raw ingestion (append-only, dedupe on load) ----------
CREATE TABLE IF NOT EXISTS maleo_bronze.fact_content_performance_raw
(
    content_id String,
    brand_id String,
    platform_id UInt8,
    creator_id String,
    product_id String,
    campaign_id String,
    date Date,
    views UInt64,
    likes UInt64,
    comments UInt64,
    shares UInt64,
    saves UInt64,
    engagement_total UInt64,
    engagement_rate Float64,
    video_duration_sec UInt16,
    completed_views UInt64,
    new_followers UInt64,
    watch_time_sec UInt64,
    product_impressions UInt64,
    product_clicks UInt64,
    orders UInt64,
    buyers UInt64,
    units_sold UInt64,
    gmv UInt64,
    revenue Int64,
    refunds UInt64,
    commission UInt64,
    ad_spend UInt64,
    scenario String,
    ingested_at DateTime DEFAULT now()
)
ENGINE = MergeTree
PARTITION BY toYYYYMM(date)
ORDER BY (date, content_id);

CREATE TABLE IF NOT EXISTS maleo_bronze.dim_content_raw
(
    content_id String,
    brand_id String,
    platform_id UInt8,
    creator_id String,
    product_id String,
    campaign_id String,
    publish_date Date,
    publish_hour UInt8,
    content_pillar String,
    content_type String,
    content_objective String,
    content_category String,
    is_paid UInt8,
    yellow_cart UInt8,
    gmv_max_status String,
    funnel_stage String,
    thumbnail_title String,
    supers_category String,
    template String,
    caption_tonality String,
    footage_category String,
    creative_frames UInt8,
    supers_per_frame Float64,
    video_duration_sec UInt16,
    scenario String
)
ENGINE = MergeTree
ORDER BY (content_id);

-- ---------- SILVER: cleaned, typed, deduplicated ----------
CREATE TABLE IF NOT EXISTS maleo_silver.fact_content_performance
(
    content_id String,
    brand_id String,
    platform_id UInt8,
    creator_id String,
    product_id String,
    campaign_id String,
    date Date,
    views UInt64,
    likes UInt64,
    comments UInt64,
    shares UInt64,
    saves UInt64,
    engagement_total UInt64,
    video_duration_sec UInt16,
    completed_views UInt64,
    new_followers UInt64,
    watch_time_sec UInt64,
    product_impressions UInt64,
    product_clicks UInt64,
    orders UInt64,
    buyers UInt64,
    units_sold UInt64,
    gmv UInt64,
    revenue Int64,
    refunds UInt64,
    commission UInt64,
    ad_spend UInt64
)
ENGINE = ReplacingMergeTree
PARTITION BY toYYYYMM(date)
ORDER BY (content_id, date);

CREATE TABLE IF NOT EXISTS maleo_silver.dim_content
(
    content_id String,
    brand_id String,
    platform_id UInt8,
    creator_id String,
    product_id String,
    campaign_id String,
    publish_date Date,
    publish_hour UInt8,
    content_pillar String,
    content_type String,
    content_objective String,
    content_category String,
    is_paid UInt8,
    yellow_cart UInt8,
    gmv_max_status String,
    funnel_stage String,
    thumbnail_title String,
    supers_category String,
    template String,
    caption_tonality String,
    footage_category String,
    creative_frames UInt8,
    supers_per_frame Float64,
    video_duration_sec UInt16
)
ENGINE = ReplacingMergeTree
ORDER BY content_id;

CREATE TABLE IF NOT EXISTS maleo_silver.fact_ad_spend
(
    date Date,
    brand_id String,
    platform_id UInt8,
    content_id String,
    ad_spend UInt64,
    impressions UInt64,
    clicks UInt64
)
ENGINE = ReplacingMergeTree
PARTITION BY toYYYYMM(date)
ORDER BY (content_id, date);

-- ---------- GOLD: business-ready marts ----------
CREATE TABLE IF NOT EXISTS maleo_gold.mart_daily_performance
(
    date Date,
    brand_id String,
    platform_id UInt8,
    views UInt64,
    engagement_total UInt64,
    product_impressions UInt64,
    product_clicks UInt64,
    orders UInt64,
    buyers UInt64,
    units_sold UInt64,
    gmv UInt64,
    revenue Int64,
    refunds UInt64,
    commission UInt64,
    ad_spend UInt64
)
ENGINE = ReplacingMergeTree
PARTITION BY toYYYYMM(date)
ORDER BY (date, brand_id, platform_id);

CREATE TABLE IF NOT EXISTS maleo_gold.mart_product_performance
(
    product_id String,
    product_name String,
    category_id String,
    category_name String,
    views UInt64,
    product_impressions UInt64,
    product_clicks UInt64,
    orders UInt64,
    buyers UInt64,
    units_sold UInt64,
    gmv UInt64,
    revenue Int64,
    refunds UInt64,
    commission UInt64,
    gpm Float64,
    ctr Float64,
    click_to_order_rate Float64,
    refund_rate Float64
)
ENGINE = ReplacingMergeTree
ORDER BY product_id;

CREATE TABLE IF NOT EXISTS maleo_gold.mart_creative_performance
(
    template String,
    caption_tonality String,
    content_pillar String,
    n_content UInt64,
    views UInt64,
    product_impressions UInt64,
    product_clicks UInt64,
    orders UInt64,
    gmv UInt64,
    revenue Int64,
    engagement_rate Float64,
    ctr Float64,
    gpm Float64,
    click_to_order_rate Float64,
    video_completion_rate Float64
)
ENGINE = ReplacingMergeTree
ORDER BY (template, caption_tonality, content_pillar);

CREATE TABLE IF NOT EXISTS maleo_gold.mart_executive_summary
(
    period String,
    gmv UInt64,
    revenue Int64,
    orders UInt64,
    buyers UInt64,
    units_sold UInt64,
    views UInt64,
    ctr Float64,
    gpm Float64,
    conversion_rate Float64,
    engagement_rate Float64,
    refund_rate Float64,
    aov Float64
)
ENGINE = ReplacingMergeTree
ORDER BY period;
