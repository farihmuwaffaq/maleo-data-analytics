# Metric Coverage Matrix

Mapping of portfolio target metrics/dimensions to repository coverage. Column names are generic; no proprietary definitions or actual values are reproduced.

Status: **IMPLEMENTED** (code + test), **DEMONSTRATED** (notebook/dashboard on synthetic data), **CONCEPTUAL** (documented only), **NOT IMPLEMENTED**.

Source references are read-only study of a reference spreadsheet used to understand analysis needs; the spreadsheet itself is not published and its structure informed the *shape* of the independently generated synthetic dataset only.

## Social media performance metrics

| Metric | Repo coverage | Status | Evidence |
|---|---|---|---|
| Video Views | Synthetic + marts + dashboards | IMPLEMENTED | `src/synthetic/generator.py`, `gold.mart_daily_performance`, dashboards |
| Likes / Comments / Shares / Saves | Synthetic + existing social projects | IMPLEMENTED | `src/synthetic/generator.py`, `projects/02`, `shared/python/synthetic.py` |
| Total Engagement | Synthetic + KPI framework | IMPLEMENTED | `src/metrics/kpi.py` (`engagement_rate`) |
| Engagement Rate | Ratio-of-sums definition + tests | IMPLEMENTED | `src/metrics/kpi.py`, `tests/test_advanced_analytics.py` |
| New Followers | Synthetic fact column | IMPLEMENTED | `fact_content_performance.new_followers` |
| Watch Time | Synthetic (seconds) | IMPLEMENTED | `watch_time_sec` |
| Video Duration | Synthetic + duration buckets | IMPLEMENTED | `video_duration_sec`, `projects/08` duration analysis |
| Video Completion Rate | `completed_views / views` | IMPLEMENTED | `src/metrics/kpi.py`, project 08 |

## Social commerce performance metrics

| Metric | Coverage | Status | Evidence |
|---|---|---|---|
| GMV | Central KPI | IMPLEMENTED | `src/metrics/kpi.py`, `projects/07` |
| Revenue | GMV − refunds | IMPLEMENTED | `src/metrics/kpi.py`, `projects/07` |
| Attributed GMV (shoppable video) | Modelled as GMV on content grain | DEMONSTRATED | `fact_content_performance.gmv` (synthetic attribution rule) |
| GPM | GMV / views × 1000 | IMPLEMENTED | `src/metrics/kpi.py`, `gold.mart_product_performance.gpm` |
| Unit Sales | Synthetic + marts | IMPLEMENTED | `units_sold` |
| Orders | Synthetic + marts | IMPLEMENTED | `orders` |
| Buyers | Synthetic | IMPLEMENTED | `buyers` (buyers ≤ orders enforced) |
| Customers | Alias of buyers | DEMONSTRATED | `buyers` |
| Estimated Commission | Synthetic + rate metric | IMPLEMENTED | `commission`, `commission_rate` |
| Refund Amount / Rate | Synthetic + KPI | IMPLEMENTED | `refunds`, `refund_rate` |
| Product Impressions | Synthetic | IMPLEMENTED | `product_impressions` |
| Product Clicks | Synthetic | IMPLEMENTED | `product_clicks` |
| CTR (product) | Clicks / impressions | IMPLEMENTED | `src/metrics/kpi.py` |
| Click-to-Order Rate | Orders / clicks | IMPLEMENTED | `src/metrics/kpi.py` |
| Video-to-Live clicks / rate | Not modelled | NOT IMPLEMENTED | — |
| Video Finish Rate | Same as completion rate | IMPLEMENTED | `video_completion_rate` |

## Content / creative dimensions

| Dimension | Coverage | Status | Evidence |
|---|---|---|---|
| Content Pillar | Synthetic + project 08 | IMPLEMENTED | `content_pillar` |
| Content Type | Synthetic | IMPLEMENTED | `content_type` |
| Content Category | Synthetic | IMPLEMENTED | `content_category` |
| Ideation | Placeholder column | DEMONSTRATED | `dim_content` (null-tolerant) |
| Content Objective | Synthetic + funnel analysis | IMPLEMENTED | `content_objective` |
| Content Segment | Placeholder | DEMONSTRATED | `dim_content` |
| Product / Product Category | Synthetic dims | IMPLEMENTED | `dim_product`, `dim_product_category` |
| Organic/Paid | Synthetic + dashboards | IMPLEMENTED | `is_paid` |
| Yellow Cart | Synthetic flag | IMPLEMENTED | `yellow_cart` |
| GMV Max Status | Synthetic status only | DEMONSTRATED | `gmv_max_status` (authorization status; not campaign performance) |
| Marketing Funnel stage | Synthetic + project 09 | IMPLEMENTED | `funnel_stage` |
| Capsule Theme | Placeholder | DEMONSTRATED | `dim_content` |
| Thumbnail Title / Supers Category / Template / Caption Tonality / Footage / Frames / Supers per Frame | Synthetic creative dims | IMPLEMENTED | `dim_content`, project 08 |
| Publishing Time / Day | Hour + date | IMPLEMENTED | `publish_hour`, `publish_date` |

## Temporal dimensions

| Dimension | Status | Evidence |
|---|---|---|
| Date / Week / Month / Quarter / Year | IMPLEMENTED | `date`, marts; `period_growth`, `gold.mart_executive_summary` |
| Hour / Day of Week | IMPLEMENTED | `publish_hour`; day-of-week derivable from `date` |

## Advertising metrics

| Metric | Status | Evidence |
|---|---|---|
| Ad Spend | IMPLEMENTED (synthetic paid rows only) | `fact_ad_spend` |
| ROAS / CPA / CPC / CPM | IMPLEMENTED (definitions + tested formulas on synthetic spend) | `src/metrics/kpi.py`; ad-spend-based calculations |
| Real platform ad metrics | NOT IMPLEMENTED | No external ad-platform connection |

## Source limitations

- Reference spreadsheet was reviewed read-only for *conceptual* coverage (sheets: content-level master data, GMV per-video exports, competitor monthly review, GMV Max authorization status, tracker sheets). No values, formulas, or identifiers were copied; only the *metric names listed above* guided the synthetic schema.
- GMV Max sheet verified to contain authorization status fields only (video ID, status, authorization type) — no advertising spend/performance columns; therefore GMV Max *campaign performance* analysis is NOT IMPLEMENTED and ad metrics rest solely on the synthetic `fact_ad_spend`.
- Video-to-Live interactions not modelled (not in scope of the independently generated dataset).
