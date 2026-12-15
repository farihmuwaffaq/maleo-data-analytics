# Implementation Architecture — Actual Repository

Only components that exist in this repository and are exercised by code, tests, or the demo pipeline are shown. Everything else is listed as conceptual in [`conceptual-architecture.md`](conceptual-architecture.md).

![Implementation architecture](assets/implementation-architecture.svg)

PNG fallback: [`assets/implementation-architecture.png`](assets/implementation-architecture.png)
Editable source: [`assets/implementation-architecture.mmd`](assets/implementation-architecture.mmd)

## Actual pipeline

```text
src/synthetic/generator.py (seed=42)
  → data/synthetic/{small,medium,large}/*.csv
  → pipelines/run_pipeline.py
      1. write synthetic CSVs
      2. src/warehouse/local_warehouse.py (DuckDB)
           bronze.*  ← raw CSVs
           silver.*  ← deduplicated/typed
           gold.*    ← mart_daily_performance, mart_product_performance,
                        mart_creative_performance, mart_executive_summary
      3. src/validation/quality.py (13 checks)
      4. projects/07, 08, 09 analyses → outputs/*.csv, *.json
      5. automation/insights/generate_insights.py → automation/examples/example_daily_insight.json
  → dashboards/app.py (Streamlit, reads analytics_small.duckdb)
```

## Implemented components

| Component | Path | Verified by |
|---|---|---|
| Synthetic data generator | `src/synthetic/generator.py` | `tests/test_advanced_analytics.py` |
| KPI framework + safe division | `src/metrics/kpi.py` | unit tests |
| Shared analytics helpers | `src/transformation/analytics.py` | unit tests |
| Local warehouse (DuckDB) | `src/warehouse/local_warehouse.py` | unit + pipeline tests |
| ClickHouse DDL reference | `sql/ddl/clickhouse_schema.sql` | reviewed (not executed; Docker unavailable) |
| Data quality checks | `src/validation/quality.py` | unit tests + pipeline |
| Project 07 e-commerce analysis | `projects/07-ecommerce-performance-analytics/src/analysis.py` | unit tests + pipeline |
| Project 08 creative intelligence | `projects/08-creative-content-intelligence/src/analysis.py` | unit tests + pipeline |
| Project 09 funnel analytics | `projects/09-marketing-funnel-analytics/src/analysis.py` | unit tests + pipeline |
| Daily insight generator (rule-based + optional LLM hook) | `automation/insights/generate_insights.py` | unit tests |
| Dashboards (5 pages) | `dashboards/app.py` | rendered screenshots in `dashboards/screenshots/` |
| Pipeline runner | `pipelines/run_pipeline.py` | run on small/medium/large |
| Docs validator | `tests/validate_docs.py` | run locally |
| CI workflow | `.github/workflows/ci.yml` | defined; runs on GitHub |

## Existing portfolio components retained

| Project | Path | Status |
|---|---|---|
| 01 Database → Spreadsheet Automation | `projects/01-database-to-spreadsheet-automation/` | Unchanged |
| 02 Social Media Scraping | `projects/02-social-media-scraping/` | Unchanged (notebook root fix from PR #1) |
| 03 Social Listening | `projects/03-social-listening/` | Unchanged |
| 04 Competitor Benchmarking | `projects/04-competitor-benchmarking/` | Unchanged |
| 05 Social Media Reporting | `projects/05-social-media-reporting/` | Unchanged |
| 06 KOL Campaign Analysis | `projects/06-kol-campaign-analysis/` | Unchanged |
| System architecture docs (PR #1) | `docs/07-system-architecture*.md`, `docs/assets/system-architecture.*` | Retained |

## Explicitly conceptual (not in code)

Lark Base, Lark Dashboard, Tableau, Looker, Prefect, Astronomer/Airflow, Airbyte, n8n, AnyCross, Chat Card delivery, LLM-generated insights (only an optional rewrite hook exists), live platform scraping at scale, and any production ClickHouse instance.
