# KPI Framework

Single source of truth: `src/metrics/kpi.py` (`METRICS` dict + `ratio` / `safe_div` / `kpi_summary` / `period_growth`). All ratios are **ratio-of-sums** over summed numerators and denominators; safe division returns `NaN` on zero/missing denominators.

| Metric | Formula | Unit | Grain | Edge cases |
|---|---|---|---|---|
| `gmv` | `SUM(gmv)` | IDR | content-day | non-negative |
| `revenue` | `SUM(revenue)` = `gmv - refunds` | IDR | content-day | ≤ gmv |
| `views` | `SUM(views)` | count | content-day | ≥ completed_views |
| `orders` | `SUM(orders)` | count | content-day | ≤ clicks |
| `buyers` | `SUM(buyers)` | count | content-day | ≤ orders |
| `units_sold` | `SUM(units_sold)` | count | content-day | ≥ orders |
| `ctr` | `SUM(product_clicks) / SUM(product_impressions)` | ratio | content-day | NaN if 0 impressions |
| `gpm` | `SUM(gmv) / SUM(views) * 1000` | IDR / 1k views | content-day | NaN if 0 views |
| `click_to_order_rate` | `SUM(orders) / SUM(product_clicks)` | ratio | content-day | NaN if 0 clicks |
| `conversion_rate` | `SUM(orders) / SUM(views)` | ratio | content-day | NaN if 0 views |
| `engagement_rate` | `SUM(engagement_total) / SUM(views)` | ratio | content-day | NaN if 0 views |
| `refund_rate` | `SUM(refunds) / SUM(gmv)` | ratio | content-day | NaN if 0 gmv |
| `aov` | `SUM(revenue) / SUM(orders)` | IDR | content-day | NaN if 0 orders |
| `commission_rate` | `SUM(commission) / SUM(revenue)` | ratio | content-day | NaN if 0 revenue |
| `video_completion_rate` | `SUM(completed_views) / SUM(views)` | ratio | content-day | NaN if 0 views |
| `roas` | `SUM(attributed_revenue) / SUM(spend)` | ratio | campaign-day | synthetic ad spend only |
| `cpa` | `SUM(spend) / SUM(conversions)` | IDR | campaign-day | synthetic ad spend only |
| `cpc` | `SUM(spend) / SUM(clicks)` | IDR | campaign-day | synthetic ad spend only |
| `cpm` | `SUM(spend) / SUM(impressions) * 1000` | IDR | campaign-day | synthetic ad spend only |

## Period comparison

`period_growth(df, metric, period_col="date")` compares the latest calendar month (or latest period present) against the previous one using summed totals. Returns `{current, previous, growth}`; all `NaN` on empty input.

## Conventions

- Currency: IDR (integer synthetic values).
- Timezone: `Asia/Jakarta` for all reporting dates; date column is a calendar date (end date exclusive in range filters).
- Rates returned as decimals (`0.064` = 6.4%); dashboards format as percentages.
- No averages of averages.
