# 07 — E-commerce & Social Commerce Analytics

Analyzes product- and content-level social commerce performance on the synthetic warehouse.

## What it does

- Executive KPIs: GMV, revenue, views, orders, buyers, units, CTR, GPM, conversion, engagement, refund rate, AOV, completion rate.
- Product performance table with per-product CTR, GPM, click-to-order rate, refund rate.
- Month-over-month revenue growth.
- Rule-based findings with recommendations.

## Files

| File | Purpose |
|---|---|
| `src/analysis.py` | Analysis logic + CLI runner (`python projects/07-ecommerce-performance-analytics/src/analysis.py`) |
| `sql/product_performance.sql` | Reference SQL for the product mart (DuckDB/ClickHouse-compatible) |
| `sql/period_growth.sql` | Reference SQL for monthly revenue growth |
| `notebooks/07_ecommerce_analysis.ipynb` | Executable demo on small synthetic data |
| `outputs/` | Generated CSVs/JSON from the last pipeline run (gitignored) |

## Run

```powershell
python pipelines/run_pipeline.py --scale small
python projects/07-ecommerce-performance-analytics/src/analysis.py
```

## Data

Synthetic only. Grain: one row per content per date (`silver.fact_content_performance`). All metrics use ratio-of-sums from `src/metrics/kpi.py`.
