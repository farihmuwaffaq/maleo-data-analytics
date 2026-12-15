# Maleo Data Analytics Portfolio

End-to-end social media & social commerce data analytics portfolio: scraping, social listening, database-to-spreadsheet automation, competitor benchmarking, reporting, KOL analysis, and now an advanced analytics layer with a local DuckDB warehouse, KPI framework, creative intelligence, funnel analytics, dashboards, and AI insight automation.

> **English** | [Bahasa Indonesia](README.id.md)

---

## System architecture

A conceptual end-to-end reference is in [`docs/architecture/conceptual-architecture.md`](docs/architecture/conceptual-architecture.md). The actual components implemented and verified in this repository are shown in [`docs/architecture/implementation-architecture.md`](docs/architecture/implementation-architecture.md).

![System architecture](docs/assets/system-architecture.svg)

Legacy system overview: [`docs/07-system-architecture.md`](docs/07-system-architecture.md).

![Implementation architecture](docs/architecture/assets/implementation-architecture.png)

**Architecture summary**

| Layer | Implemented / demonstrated | Conceptual / proposed |
|---|---|---|
| Data sources | Social platforms, content metadata, creative attributes, synthetic generator | Aggregator APIs, competitor APIs, e-commerce DB |
| Ingestion | Python, CSV/JSON batch, local pipeline | Spreadsheet connector, web scraping templates |
| Orchestration | `pipelines/run_pipeline.py`, GitHub Actions CI | Prefect, Airflow/Airbyte, n8n |
| Data warehouse | DuckDB medallion (bronze/silver/gold) | ClickHouse Cloud (DDL provided) |
| Transformation | SQL + Python transforms, KPI framework, ratio-of-sums | â€” |
| Data quality | 13 automated checks + DQ report | Freshness alerting |
| Consumption | Streamlit dashboards, notebooks, Excel/Sheets exports | Tableau, Looker, Lark Dashboard |
| AI & automation | Rule-based daily insights, JSON schema, n8n template | LLM rewrite hook, chat delivery |

---

## What this repository demonstrates

```text
Data sources (synthetic platforms, content metadata, creative attributes, product catalog)
  â†’ Synthetic generation (fictional brands, platforms, creators, products, campaigns)
  â†’ Local pipeline (generate â†’ load â†’ validate â†’ analyze â†’ insight)
  â†’ DuckDB medallion warehouse (bronze/silver/gold)
  â†’ Data quality checks (13 invariants)
  â†’ KPI framework (ratio-of-sums, safe division)
  â†’ E-commerce analytics (GMV, revenue, CTR, GPM, refunds, AOV, commission)
  â†’ Creative intelligence (pillar, template, tonality, duration, correlates)
  â†’ Funnel analytics (views â†’ impressions â†’ clicks â†’ orders, aggregate proxy)
  â†’ Streamlit dashboards (5 pages)
  â†’ Rule-based daily KPI insights + optional LLM rewrite
```

## Projects

| # | Project | What it shows | Runnable demo |
|---|---|---|---|
| 01 | [Database â†’ Spreadsheet Automation](projects/01-database-to-spreadsheet-automation/) | Apps Script + ClickHouse HTTP API, daily trigger, safe manual columns | SQL + Apps Script templates |
| 02 | [Social Media Scraping](projects/02-social-media-scraping/) | TikTok/IG/YouTube/X scrapers, standard schema, dedupe, summaries | 3 notebooks |
| 03 | [Social Listening](projects/03-social-listening/) | Query design, noise removal, sentiment & topic summary | 1 notebook |
| 04 | [Competitor Benchmarking](projects/04-competitor-benchmarking/) | Follower growth & content benchmark SQL | 1 notebook |
| 05 | [Social Media Reporting](projects/05-social-media-reporting/) | Metricool formatter, KPI calculator, 4-layer workbook | 3 notebooks |
| 06 | [KOL Campaign Analysis](projects/06-kol-campaign-analysis/) | Link-based KOL metrics: ER, CPV, CPE, phase/tier breakdown | 1 notebook |
| 07 | [E-commerce & Social Commerce Analytics](projects/07-ecommerce-performance-analytics/) | Product/brand-level GMV, revenue, CTR, GPM, refund, AOV | Notebook + analysis script |
| 08 | [Creative & Content Intelligence](projects/08-creative-content-intelligence/) | Pillar/template/tonality/duration associations with performance | Notebook + analysis script |
| 09 | [Marketing Funnel & Conversion Analytics](projects/09-marketing-funnel-analytics/) | Aggregate funnel proxy, step conversion, median-split segments | Notebook + analysis script |

## Technology stack

| Capability | Implemented / demonstrated | Conceptual / proposed |
|---|---|---|
| Orchestration | `pipelines/run_pipeline.py`, GitHub Actions CI | Prefect, Airflow, Airbyte, n8n |
| Data warehouse | DuckDB medallion local warehouse | ClickHouse Cloud (DDL reference) |
| Data extraction | Python scrapers, SQL templates, Apps Script HTTP client | Public & competitor APIs |
| Processing | Python (pandas, numpy, duckdb), SQL (DuckDB/ClickHouse dialect) | â€” |
| Reporting | Google Sheets, Excel (openpyxl), Metricool formatter, Streamlit | Tableau, Looker, Lark Dashboard |
| Business intelligence | Streamlit dashboards (5 pages) + analytical notebooks | Tableau, Looker, brand-specific views |
| AI / workflow automation | Rule-based daily KPI insights, JSON schema, n8n template, optional LLM hook | LLM-generated insights, Lark/AnyCross chat delivery |

## Quick start

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# Run all tests
.\.venv\Scripts\python.exe -m pytest tests\ -q

# Validate docs, links, mermaid render
.\.venv\Scripts\python.exe tests\validate_docs.py

# Run the full analytical pipeline on synthetic data
.\.venv\Scripts\python.exe pipelines\run_pipeline.py --scale small

# Resilient orchestrator: retries, per-step manifest (docs/benchmarks/orchestrator_<scale>.json)
.\.venv\Scripts\python.exe pipelines\orchestrator.py --scale small

# Start dashboards
.\.venv\Scripts\python.exe -m streamlit run dashboards\app.py

# Execute every demo notebook (synthetic data, offline)
.\.venv\Scripts\python.exe tests\run_notebooks.py
```

All notebooks run in **demo mode** on synthetic data generated by `src/synthetic/generator.py`. No database, cookies, or client data needed.

## Repository structure

```text
maleo-data-analytics/
â”œâ”€â”€ .github/workflows/      # CI (lint, pytest, docs validation, secret scan, pipeline smoke, notebooks)
â”œâ”€â”€ automation/             # AI daily insights: prompt, schema, n8n template, rule-based generator
â”œâ”€â”€ dashboards/             # Streamlit app + rendered screenshots
â”œâ”€â”€ data/synthetic/small/   # Small synthetic dataset (10 tables, committed for demos)
â”œâ”€â”€ docs/                   # Documentation + architecture + audit + data model + metrics
â”‚   â”œâ”€â”€ architecture/       # Conceptual & implementation architecture
â”‚   â”œâ”€â”€ audit/              # Capability assessment, metric coverage, reference-spreadsheet notes
â”‚   â”œâ”€â”€ benchmarks/         # Pipeline timing results
â”‚   â”œâ”€â”€ data-model/         # Star schema / medallion data model
â”‚   â””â”€â”€ metrics/            # KPI framework
â”œâ”€â”€ pipelines/              # End-to-end pipeline runner
â”œâ”€â”€ projects/               # 9 capability projects (07-09 new)
â”œâ”€â”€ shared/                 # Legacy Python helpers, SQL conventions, Apps Script & spreadsheet notes
â”œâ”€â”€ sql/ddl/                # ClickHouse reference DDL
â”œâ”€â”€ src/                    # Synthetic generator, KPI, warehouse, transformation, validation
â”œâ”€â”€ tests/                  # Unit tests + notebook runner + docs validator
â”œâ”€â”€ .env.example            # Local config template (no secrets)
â”œâ”€â”€ docker-compose.yml      # Optional ClickHouse local reference (not required for demo)
â”œâ”€â”€ Makefile                # install / test / docs / pipeline / dashboard / lint
â””â”€â”€ requirements.txt
```

## Documentation

- [01 â€” Portfolio Overview](docs/01-overview.md)
- [02 â€” Data Sources](docs/02-data-sources.md)
- [03 â€” Metric Definitions](docs/03-metric-definitions.md)
- [04 â€” Reporting Workflow](docs/04-reporting-workflow.md)
- [05 â€” Quality Control](docs/05-quality-control.md)
- [06 â€” Folder & Naming Conventions](docs/06-foldering-naming.md)
- [07 â€” System Architecture](docs/07-system-architecture.md)
- [Architecture â€” Conceptual Reference](docs/architecture/conceptual-architecture.md)
- [Architecture â€” Implementation](docs/architecture/implementation-architecture.md)
- [Audit â€” Repository Capability Assessment](docs/audit/repository-capability-assessment.md)
- [Audit â€” Metric Coverage Matrix](docs/audit/metric-coverage-matrix.md)
- [Audit â€” Reference Spreadsheet Assessment](docs/audit/reference-spreadsheet-assessment.md)
- [Data Model â€” Star Schema & Medallion](docs/data-model/star-schema.md)
- [Metrics â€” KPI Framework](docs/metrics/kpi-framework.md)
- [Dashboards](dashboards/README.md)
- [Automation Insights](automation/README.md)

## Reliability, LLM validation & verification

- **Resilient orchestrator** — `pipelines/orchestrator.py` wraps generate → warehouse → quality → analyse → insights with per-step retry/backoff, fail-fast option, and a JSON run manifest (`docs/benchmarks/orchestrator_small.json`). Tests: `tests/test_orchestrator.py`.
- **LLM rewrite guardrails** — `automation/insights/validation.py` validates LLM output against `automation/insights/schema.json` (Draft 2020-12), rejects any change to metric numbers/anomaly/reporting period, and falls back to rule-based output on failure. Tests: `tests/test_insight_validation.py`.
- **Test suite** — 34 pytest tests (core analytics, helpers, orchestrator, insight validation), 13 data-quality checks, docs validator, automation payload validator.
- **Notebook execution** — `tests/run_notebooks.py` runs all 12 demo notebooks offline on synthetic data.
- **Benchmarks** — `docs/benchmarks/pipeline_{small,medium,large}.json` record deterministic synthetic pipeline timings (fact rows: 666 / 10,000 / 40,000).

### Benchmark snapshot (local, Python 3.15, Windows)

| Scale | Fact rows | Generate (s) | Warehouse load (s) | Analysis (s) | Quality |
|---|---:|---:|---:|---:|---|
| small | 666 | 1.17 | 0.59 | 0.54 | 13/13 PASS |
| medium | 10,000 | 1.57 | 1.14 | 0.93 | 13/13 PASS |
| large | 40,000 | 2.76 | 2.69 | 1.86 | 13/13 PASS |
| xlarge (`tests/benchmark_xlarge.py`, 1,000,000 content rows) | 333,333 | 12.40 | 6.66 | quality 0.22 | 13/13 PASS |

xlarge: storage 56.6 MB DuckDB; single machine, Python 3.15, Windows; generator scale injected in-memory only. Timings are single-machine wall-clock measurements on synthetic data; they are not production throughput claims.

### Implementation status (honest)

| Layer | Status |
|---|---|
| DuckDB medallion warehouse + pipeline + dashboards | **Implemented and executed** |
| Rule-based insights + JSON schema + LLM rewrite validation/fallback | **Implemented; mock-tested** (no verified live LLM call) |
| Resilient orchestrator (retries, backoff, manifest) | **Implemented and tested** |
| ClickHouse | **DDL/code provided; runtime unverified** (no ClickHouse instance) |
| Prefect / Airflow / dbt | **Not implemented** — conceptual/future |
| n8n workflow | **Template only** — not executed |
| Live LLM integration | **Not verified** — optional hook only |
## Data safety

This repository contains **no client data, credentials, cookies, or real handles**.

- ClickHouse credentials stay in Apps Script Script Properties or local `.env` (gitignored).
- Cookies/session files are local and gitignored.
- Sample data uses fictional brands, platforms, creators, products, and synthetic numbers.
- Real exports go to `outputs/` or `raw_data/`, both gitignored.
- The architecture diagrams are generic, independently designed references. They do not expose client names, internal endpoints, production schemas, or real performance metrics. The original internal presentation screenshot and reference spreadsheet are not published here.

## Metric conventions

| Metric | Formula |
|---|---|
| Engagement | `likes + comments + shares + saves` |
| ER | `engagement_total / views` (ratio of sums) |
| CTR | `product_clicks / product_impressions` |
| GPM | `gmv / views * 1000` |
| Click-to-order rate | `orders / product_clicks` |
| Refund rate | `refunds / gmv` |
| ROAS / CPA / CPC / CPM | synthetic ad spend only |

Full definitions: [docs/metrics/kpi-framework.md](docs/metrics/kpi-framework.md).

## License

MIT â€” see [LICENSE](LICENSE).

