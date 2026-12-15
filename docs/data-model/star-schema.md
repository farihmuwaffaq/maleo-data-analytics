# Star Schema & Medallion Data Model

Local runnable implementation: DuckDB (`src/warehouse/local_warehouse.py`). Production reference DDL: ClickHouse (`sql/ddl/clickhouse_schema.sql`). All data synthetic.

## ERD

```mermaid
erDiagram
    dim_brand ||--o{ dim_product : has
    dim_product_category ||--o{ dim_product : classifies
    dim_brand ||--o{ dim_content : publishes
    dim_platform ||--o{ dim_content : hosts
    dim_creator ||--o{ dim_content : creates
    dim_product ||--o{ dim_content : promotes
    dim_campaign ||--o{ dim_content : groups
    dim_content ||--|| fact_content_performance : measures
    dim_brand ||--o{ fact_ad_spend : funds
    dim_platform ||--o{ fact_ad_spend : bills
    dim_campaign ||--o{ fact_ad_spend : runs

    dim_brand { string brand_id PK  string brand_name  bool is_competitor }
    dim_platform { string platform_id PK  string platform }
    dim_product_category { string category_id PK  string category_name }
    dim_product { string product_id PK  string product_name  string category_id FK  float unit_price }
    dim_creator { string creator_id PK  string creator_name  string creator_tier }
    dim_campaign { string campaign_id PK  string campaign_name  string objective }
    dim_content { string content_id PK  string product_id FK  string content_pillar  string content_objective  int video_duration_sec }
    fact_content_performance { string content_id PK,FK  date date  bigint views  bigint orders  bigint gmv  bigint revenue  bigint refunds }
    fact_ad_spend { string spend_id PK  date date  string campaign_id FK  bigint spend  bigint impressions  bigint clicks  bigint conversions }
```

## Tables

| Table | Grain | Key | Notes |
|---|---|---|---|
| `dim_brand` | 1 row per brand | `brand_id` | 10 fictional brands; `is_competitor` flag |
| `dim_platform` | 1 row per platform | `platform_id` | 5 fictional platforms |
| `dim_product_category` | 1 row per category | `category_id` | 20 categories |
| `dim_product` | 1 row per product | `product_id` | 100 products, FK `category_id` |
| `dim_creator` | 1 row per creator | `creator_id` | 100 creators |
| `dim_campaign` | 1 row per campaign | `campaign_id` | 8 campaigns |
| `dim_content` | 1 row per content item | `content_id` | creative attributes, objective, funnel stage, paid flag |
| `fact_content_performance` | 1 row per content per date | `content_id` + `date` | additive metrics + derived ratios; `revenue = gmv - refunds` |
| `fact_ad_spend` | 1 row per campaign per day | `spend_id` | synthetic paid spend only; source for ROAS/CPA/CPC/CPM |
| `fact_daily_performance` | 1 row per date/brand/platform | composite | additive rollup of content facts; do **not** join to content facts without grouping |

## Medallion layers

| Layer | Schema | Transformation |
|---|---|---|
| Bronze | `bronze.*` | Raw CSV load as text via `read_csv_auto` |
| Silver | `silver.*` | Typed, deduplicated (`SELECT DISTINCT`), non-negative guards, `revenue = gmv - refunds` recomputed |
| Gold | `gold.*` | Business marts: `mart_daily_performance`, `mart_product_performance`, `mart_creative_performance`, `mart_executive_summary` |

## Invariants enforced

- `product_clicks <= product_impressions`
- `orders <= product_clicks`
- `buyers <= orders`
- `units_sold >= orders`
- `completed_views <= views`
- `refunds <= gmv`
- `revenue = gmv - refunds`
- `engagement_total = likes + comments + shares + saves`
- No duplicate `content_id`, no orphan FKs, no invalid dates
- `fact_daily_performance` totals equal content-fact totals

See `src/validation/quality.py` for the 13 executable checks.
