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
| Transformation | SQL + Python transforms, KPI framework, ratio-of-sums | — |
| Data quality | 13 automated checks + DQ report | Freshness alerting |
| Consumption | Streamlit dashboards, notebooks, Excel/Sheets exports | Tableau, Looker, Lark Dashboard |
| AI & automation | Rule-based daily insights, JSON schema, n8n template | LLM rewrite hook, chat delivery |

---

## What this repository demonstrates

```text
Data sources (synthetic platforms, content metadata, creative attributes, product catalog)
  → Synthetic generation (fictional brands, platforms, creators, products, campaigns)
  → Local pipeline (generate → load → validate → analyze → insight)
  → DuckDB medallion warehouse (bronze/silver/gold)
  → Data quality checks (13 invariants)
  → KPI framework (ratio-of-sums, safe division)
  → E-commerce analytics (GMV, revenue, CTR, GPM, refunds, AOV, commission)
  → Creative intelligence (pillar, template, tonality, duration, correlates)
  → Funnel analytics (views → impressions → clicks → orders, aggregate proxy)
  → Streamlit dashboards (5 pages)
  → Rule-based daily KPI insights + optional LLM rewrite
```

## Projects

| # | Project | What it shows | Runnable demo |
|---|---|---|---|
| 01 | [Database → Spreadsheet Automation](projects/01-database-to-spreadsheet-automation/) | Apps Script + ClickHouse HTTP API, daily trigger, safe manual columns | SQL + Apps Script templates |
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
| Processing | Python (pandas, numpy, duckdb), SQL (DuckDB/ClickHouse dialect) | — |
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

# Start dashboards
.\.venv\Scripts\python.exe -m streamlit run dashboards\app.py

# Execute every demo notebook (synthetic data, offline)
.\.venv\Scripts\python.exe tests\run_notebooks.py
```

All notebooks run in **demo mode** on synthetic data generated by `src/synthetic/generator.py`. No database, cookies, or client data needed.

## Repository structure

```text
maleo-data-analytics/
├── .github/workflows/      # CI (lint, pytest, docs validation, secret scan, pipeline smoke, notebooks)
├── automation/             # AI daily insights: prompt, schema, n8n template, rule-based generator
├── dashboards/             # Streamlit app + rendered screenshots
├── data/synthetic/small/   # Small synthetic dataset (10 tables, committed for demos)
├── docs/                   # Documentation + architecture + audit + data model + metrics
│   ├── architecture/       # Conceptual & implementation architecture
│   ├── audit/              # Capability assessment, metric coverage, reference-spreadsheet notes
│   ├── benchmarks/         # Pipeline timing results
│   ├── data-model/         # Star schema / medallion data model
│   └── metrics/            # KPI framework
├── pipelines/              # End-to-end pipeline runner
├── projects/               # 9 capability projects (07-09 new)
├── shared/                 # Legacy Python helpers, SQL conventions, Apps Script & spreadsheet notes
├── sql/ddl/                # ClickHouse reference DDL
├── src/                    # Synthetic generator, KPI, warehouse, transformation, validation
├── tests/                  # Unit tests + notebook runner + docs validator
├── .env.example            # Local config template (no secrets)
├── docker-compose.yml      # Optional ClickHouse local reference (not required for demo)
├── Makefile                # install / test / docs / pipeline / dashboard / lint
└── requirements.txt
```

## Documentation

- [01 — Portfolio Overview](docs/01-overview.md)
- [02 — Data Sources](docs/02-data-sources.md)
- [03 — Metric Definitions](docs/03-metric-definitions.md)
- [04 — Reporting Workflow](docs/04-reporting-workflow.md)
- [05 — Quality Control](docs/05-quality-control.md)
- [06 — Folder & Naming Conventions](docs/06-foldering-naming.md)
- [07 — System Architecture](docs/07-system-architecture.md)
- [Architecture — Conceptual Reference](docs/architecture/conceptual-architecture.md)
- [Architecture — Implementation](docs/architecture/implementation-architecture.md)
- [Audit — Repository Capability Assessment](docs/audit/repository-capability-assessment.md)
- [Audit — Metric Coverage Matrix](docs/audit/metric-coverage-matrix.md)
- [Audit — Reference Spreadsheet Assessment](docs/audit/reference-spreadsheet-assessment.md)
- [Data Model — Star Schema & Medallion](docs/data-model/star-schema.md)
- [Metrics — KPI Framework](docs/metrics/kpi-framework.md)
- [Dashboards](dashboards/README.md)
- [Automation Insights](automation/README.md)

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

MIT — see [LICENSE](LICENSE).
