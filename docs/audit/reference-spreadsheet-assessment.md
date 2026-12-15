# Reference Spreadsheet Assessment

A reference spreadsheet was provided to the author to understand the analytical domain. It was downloaded read-only, inspected locally, and is **not included in this repository**.

Only generic structural observations are recorded here. No real brand names, product names, campaign IDs, creator handles, financial values, internal formulas, or confidential identifiers are disclosed.

## Sheets observed (generic labels)

| Sheet category | Count | Generic examples |
|---|---|---|
| Content master / tracker | 1 | Content metadata master with date, account, platform, publish time, pillar, product, organic/paid flag, content type, category, ideation, capsule, objective |
| Monthly performance | 1+ | Month-specific performance sheets with video metrics and commerce metrics |
| GMV export | 1 | Per-video GMV/revenue/sales/refund/commission columns |
| GMV Max authorization | 1 | Video ID, authorization status, authorization type; **not** campaign spend or performance |
| Competitor review | 1 | Competitor monthly benchmark data |
| Stitching tracker | 1 | Content ID stitching / mapping tracker |
| Scraper / live tracker | 2+ | 24-hour tracker, scraping tracker for TikTok |
| Canvas / planning | 1+ | Creative/campaign planning sheets |

## Structural patterns observed

### Content metadata

Generic columns observed: Date, Year, Month, Week, Account, Published Time, Pillar, Product, Source, Organic/Paid, Content Type, Content Category, Ideation, Capsule, Objective.

### Performance metrics

Generic columns observed: Video Views, Likes, Comments, Shares, Saved, Engagement, Engagement Rate, Video Watch Completion Rate, Time Watched, Video Duration.

### Commerce metrics

Generic columns observed: Video Revenue, Unit Sales, Orders, Buyers, Estimated Commission, Refunds, GPM, CO rate, V-to-L Clicks, Product Impressions, Product Clicks, Click-to-Order Rate.

### Funnel concept

The sheets implied an aggregate relationship: Video → Product Exposure → Product Clicks → Orders → GMV/Revenue. No event-level unique-user funnel was identified; the repository therefore implements an **aggregate conversion proxy**, not a sequential user funnel.

## What was used

- The *list of metric categories* (social, commerce, creative, funnel) guided the synthetic data schema.
- The *grain* (content per day) informed `fact_content_performance`.
- The distinction between authorization status and campaign performance informed the GMV Max handling: only `gmv_max_status` is included as a categorical dimension, not as ad performance.

## What was not used

- Real values, row counts from the source, or distributions were not copied.
- Brand names, creator handles, product names, or campaign IDs were not copied.
- Internal formulas, pivot structures, and reporting workflows were not copied.

## Limitations

- Some sheets were not deeply inspected (only headers and grain were sampled).
- Advertising spend/performance columns were not present in the GMV Max sheet; ad metrics in this portfolio rely on a synthetic `fact_ad_spend` only.
- Video-to-Live metrics were not clearly populated, so they are excluded from the synthetic dataset.
