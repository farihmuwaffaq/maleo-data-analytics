# Repository Capability Assessment

Audit of `maleo-data-analytics` at `main` (commit `2f38382`, after PR #1) against the target advanced-analytics portfolio scope.

Status values: **IMPLEMENTED** (working code + test/demo), **PARTIALLY IMPLEMENTED**, **NOT IMPLEMENTED**, **CONCEPTUAL** (documented only), **NOT APPLICABLE**, **UNVERIFIED** (cannot be checked here).

Evidence paths are relative to the repository root. Status reflects code that existed **before** this enhancement branch, unless noted as "added in this branch".

## Existing assets reviewed

| Area | Path | Note |
|---|---|---|
| Docs | `docs/01..07*.md` | Overview, sources, metrics, workflow, QA, naming, system architecture (EN + ID for 07) |
| Project 01 | `projects/01-database-to-spreadsheet-automation/` | Apps Script ClickHouse HTTP → Google Sheets, SQL templates, Python client |
| Project 02 | `projects/02-social-media-scraping/` | TikTok/IG/YouTube/X scraper templates, classifier, 3 demo notebooks |
| Project 03 | `projects/03-social-listening/` | Workflow docs, synthetic mentions, 1 demo notebook |
| Project 04 | `projects/04-competitor-benchmarking/` | 8 SQL templates, 1 demo notebook |
| Project 05 | `projects/05-social-media-reporting/` | Metricool formatter, KPI calculator, report summary, 3 demo notebooks |
| Project 06 | `projects/06-kol-campaign-analysis/` | KOL link template, scraper/metrics, 1 demo notebook |
| Shared | `shared/python/`, `shared/sql/`, `shared/spreadsheet/`, `shared/apps-script/` | Helpers, synthetic generator (social metrics), SQL conventions |
| Tests | `tests/test_helpers.py`, `tests/run_notebooks.py`, `tests/validate_docs.py` | 9 unit tests, notebook runner, docs validator |
| Examples | `examples/sample-inputs/`, `examples/sample-outputs/` | Synthetic inputs + 9 demo `.xlsx` |
| CI/CD | — | None before this branch |

## Capability matrix

| Capability | Status | Evidence |
|---|---|---|
| Data extraction (SQL templates) | IMPLEMENTED (templates) | `projects/01-.../sql/*.sql`, `projects/04-.../sql/*.sql` |
| API integration (ClickHouse HTTP) | IMPLEMENTED (Apps Script + Python client, needs credentials to run live) | `projects/01-.../apps-script/Code.gs`, `projects/01-.../clickhouse_client.py` |
| API integration (Lark, n8n, AnyCross) | CONCEPTUAL | Mentioned only in `docs/07-system-architecture.md` |
| Data scraping | PARTIALLY IMPLEMENTED | Scraper templates exist (`projects/02-.../src/*.py`); demos use synthetic data; live scraping unverified (optional deps, cookies) |
| Data cleaning | IMPLEMENTED | `shared/python/helpers.py`, `clean_text`, `to_numeric`; tests in `tests/test_helpers.py` |
| Data transformation | IMPLEMENTED (social metrics) | `projects/02-.../src/tiktok_scraper.py`, `projects/05-.../src/metricool_formatter.py` |
| Data warehouse | PARTIALLY IMPLEMENTED (SQL templates only; no runnable warehouse before) | `sql/` templates target ClickHouse tables; no DDL, no local instance |
| Data modelling (star schema, marts) | NOT IMPLEMENTED (before) → added in this branch | `docs/data-model/`, `sql/ddl/clickhouse_schema.sql`, `src/warehouse/local_warehouse.py` |
| Data orchestration | PARTIALLY IMPLEMENTED | Apps Script daily trigger (`Code.gs`); no Prefect/Airflow/Airbyte |
| Data validation | PARTIALLY IMPLEMENTED (checklists) | `docs/05-quality-control.md`, `docs/06-foldering-naming.md`; no automated DQ checks before → added |
| Social media metrics | IMPLEMENTED | `shared/python/synthetic.py`, `projects/05-.../src/kpi_calculator.py`, `projects/02-.../output_schema.md` |
| Engagement analysis | IMPLEMENTED | `er_by_followers`, `er_by_views` in `shared/python/synthetic.py`, `projects/05-.../src/kpi_calculator.py` |
| Video performance | PARTIALLY IMPLEMENTED | Views/likes/comments/shares/saves + duration in synthetic data; completion rate not modelled before → added in `src/synthetic/generator.py` |
| GMV analysis | NOT IMPLEMENTED (before) → added | No GMV code before; added `projects/07-ecommerce-performance-analytics/`, `src/metrics/kpi.py` |
| Revenue analysis | NOT IMPLEMENTED (before) → added | Same as above |
| CTR analysis | NOT IMPLEMENTED (before) → added | `src/metrics/kpi.py` (`ctr`), `projects/07`, `09` |
| GPM analysis | NOT IMPLEMENTED (before) → added | `src/metrics/kpi.py` (`gpm`), `projects/07`, `08` |
| Conversion rate analysis | NOT IMPLEMENTED (before) → added | `src/metrics/kpi.py`, `projects/09-marketing-funnel-analytics/` |
| Product sales analysis | NOT IMPLEMENTED (before) → added | `projects/07-ecommerce-performance-analytics/` |
| Refund analysis | NOT IMPLEMENTED (before) → added | `src/synthetic/generator.py`, `src/metrics/kpi.py` (`refund_rate`) |
| Commission analysis | NOT IMPLEMENTED (before) → added | `src/synthetic/generator.py`, `src/metrics/kpi.py` (`commission_rate`) |
| Creative performance | NOT IMPLEMENTED (before) → added | `projects/08-creative-content-intelligence/` |
| Content pillar analysis | PARTIALLY IMPLEMENTED | `content_pillar` in synthetic data and `classifier.py`; no pillar-level performance analysis before → added in project 08 |
| GMV Max analysis | NOT IMPLEMENTED | Only a status field in synthetic data; no GMV Max campaign performance dataset |
| Marketing funnel | NOT IMPLEMENTED (before) → added (aggregate proxy) | `projects/09-marketing-funnel-analytics/` |
| Competitor benchmarking | IMPLEMENTED (SQL + demo) | `projects/04-competitor-benchmarking/` |
| KOL performance | IMPLEMENTED (demo) | `projects/06-kol-campaign-analysis/` |
| Dashboarding | NOT IMPLEMENTED (before) → added | Streamlit dashboards in `dashboards/app.py` |
| Reporting automation | IMPLEMENTED (templates) | `projects/01-.../apps-script/Code.gs`, `projects/05-.../src/metricool_formatter.py` |
| AI-generated insights | NOT IMPLEMENTED (before) → added rule-based + optional LLM hook | `automation/insights/generate_insights.py` |
| CI/CD | NOT IMPLEMENTED (before) → added | `.github/workflows/ci.yml` |
| Advertising metrics (ROAS/CPA/CPC/CPM) | NOT IMPLEMENTED (before) → added on synthetic spend | `src/metrics/kpi.py`, `fact_ad_spend` |

## Key gaps found

1. No commerce data layer: no GMV, revenue, refund, commission, product, or conversion analysis anywhere in the repo.
2. No runnable data warehouse or data model; SQL templates targeted tables without DDL or a local engine.
3. No automated data-quality checks; only manual checklists.
4. No dashboards and no dashboard assets.
5. No AI insight / workflow automation artefacts beyond conceptual docs.
6. No CI workflow; docs validation was a local script only.
7. Demo notebooks located repo root by folder name `maleo-data-analytics`; failed when checked out under another folder name (fixed in PR #1).

## Scope decisions for this branch

- Keep projects 01–06 untouched; add projects 07–09 for the new analytical scope.
- Use DuckDB as the runnable local warehouse because Docker/ClickHouse is unavailable in the review environment; ClickHouse DDL is provided as the reference schema.
- Use Streamlit for dashboards (runnable, no external account required); Tableau/Looker/Lark remain conceptual.
- Keep all new data synthetic and fictional; reference spreadsheet and architecture screenshot were used read-only for requirements understanding and are not published.
