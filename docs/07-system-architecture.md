# 07 — System Architecture

Conceptual end-to-end reference for how data sources, the data warehouse, analytics, business intelligence, reporting automation, and AI-powered insights relate to each other.

![System architecture](assets/system-architecture.svg)

- PNG fallback: [`assets/system-architecture.png`](assets/system-architecture.png)
- Editable source: [`assets/system-architecture.mmd`](assets/system-architecture.mmd)

> **Status legend used throughout this document**
>
> | Label | Meaning |
> |---|---|
> | **Implemented** | Working code, SQL, or Apps Script in this repository, exercised by a demo or unit test |
> | **Demonstrated** | Runnable notebook using synthetic data, no live credentials |
> | **Template** | Query/script/pattern intended to be configured locally with real credentials |
> | **Conceptual** | Proposed or alternative component shown for architectural context; not built here |
>
> This architecture is a generic, independently designed reference. It contains no client names, credentials, internal endpoints, production schemas, or real performance data. The original internal presentation screenshot is not published in this repository.

---

## 1. Architecture overview

Three layers, connected left to right:

```text
Data Sources ──▶ Data Warehouse ──▶ Data Consumption
(performance +   (ClickHouse Cloud:  (operational reporting,
 categorical)     ingest → store →   BI, reporting automation,
                  process → serve)   AI & workflow automation)
```

| Layer | Purpose | Repository anchor |
|---|---|---|
| Data Sources | Platform performance metrics plus categorical content labels | `shared/python/synthetic.py`, `examples/sample-inputs/`, scrapers in project 02 |
| Data Warehouse | Central store and SQL processing layer (ClickHouse Cloud) | `projects/01-.../sql/`, `projects/04-.../sql/`, Apps Script HTTP ingestion |
| Data Consumption | Report-ready outputs, spreadsheets, dashboards, insight delivery | projects 05 and 06 notebooks, `shared/python/excel_exporter.py`, Apps Script writes |

The repository is a portfolio of **capability slices** of this architecture. Not every component is implemented end-to-end; each slice is labeled below.

## 2. Business problem and objectives

**Problem.** Social media reporting teams pull numbers from several platforms, keep content labels in spreadsheets or trackers, and rebuild the same report tables every period. Manual exports are slow, easy to get wrong, and can overwrite analyst-maintained labels.

**Objectives.**

1. One repeatable path from platform data to report-ready tables.
2. Consistent metric definitions across SQL, Python, and spreadsheets (see `docs/03-metric-definitions.md`).
3. Safe automation that preserves manual labels and never stores credentials in git.
4. Reviewable demos: every non-trivial capability runs offline on synthetic data.
5. Extensible architecture: clear seams where orchestration, BI tools, and AI workflows could attach later.

## 3. Data sources

| Source | Category | Status | Repository evidence |
|---|---|---|---|
| Metricool export (X/Twitter, Facebook, Instagram, TikTok, YouTube) | Performance | **Demonstrated** (CSV formatter) | `projects/05-social-media-reporting/src/metricool_formatter.py`, notebook 01 |
| Instagram, TikTok, YouTube, X | Performance | **Template** (scrapers) + **Demonstrated** (synthetic demos) | `projects/02-social-media-scraping/src/*.py`, `output_schema.md` |
| Public and competitor APIs | Performance | **Conceptual** | Not implemented; public-platform scrapers are the closest implemented analogue |
| Lark Base | Categorical | **Conceptual** | Referenced only as a target consumption surface; no Lark integration code exists |
| Content metadata | Categorical | **Demonstrated** (sheet columns in synthetic data) | `projects/05-social-media-reporting/spreadsheet/raw_working_summary_structure.md` |
| Content labelling | Categorical | **Demonstrated** (rule-based classifier) + manual sheet labels | `projects/02-social-media-scraping/src/classifier.py`, `docs/04-reporting-workflow.md` step 5 |
| KOL link lists | Categorical input | **Demonstrated** | `projects/06-kol-campaign-analysis/input_template/kol_links_template.csv` |
| Social listening exports | Categorical input | **Demonstrated** (synthetic mentions only) | `projects/03-social-listening/` |

## 4. Data ingestion

- **ClickHouse HTTP API** (`FORMAT JSON`) — **Template / Implemented script**. `projects/01-database-to-spreadsheet-automation/apps-script/Code.gs` reads credentials from Script Properties and runs parameterized jobs.
- **Apps Script job runner with `LockService`** — **Implemented script**. One master function (`daily_update_all_social`) executes all jobs; a helper creates the daily trigger.
- **Python client** (`clickhouse_client.py`) — **Template** for local testing and notebook parity with the Apps Script flow.
- **Scraper templates** — **Template**. Platform scrapers require local cookies/sessions (gitignored); demo notebooks never touch the network.
- **CSV / link-list batches** — **Demonstrated** via Metricool formatter and KOL link template.

Ingestion writes into designated Google Sheets tabs (`update_own_ig_db`, `update_own_tiktok_db`, ...) and clears only the DB column range so manual columns to the right survive refreshes.

## 5. Data warehouse

**ClickHouse Cloud** is the reference warehouse. In this repository the warehouse is represented by SQL templates and a local client; there is no bundled database instance.

| Concern | Status | Notes |
|---|---|---|
| Performance data storage | **Template** (SQL targets `ig_*`, `tt_*`, `x_*`, `yt_*` tables) | Table groups described in `docs/02-data-sources.md`; production schema not included |
| Categorical and labelling data storage | **Conceptual** in the warehouse; **Demonstrated** as spreadsheet columns | Labels live to the right of DB columns in report sheets |
| SQL-based data processing | **Template** | Project 01 and 04 SQL files with `{{PLACEHOLDERS}}` |
| Daily KPI aggregation | **Demonstrated** in Python; **Template** in SQL | `kpi_calculator.py`, report summary notebook |
| Reporting-ready datasets | **Demonstrated** (Excel outputs) | `examples/sample-outputs/` |
| Reporting period management | **Template** | `shared/sql/common/date_placeholders.md`; `Asia/Jakarta`, exclusive end date |

### Orchestration alternatives

| Tool | Status |
|---|---|
| Apps Script time-driven trigger (~09:30 WIB) | **Implemented script** (production path per project 01 docs) |
| Prefect | **Conceptual** — no code in repo |
| Astronomer / Airflow | **Conceptual** — no code in repo |
| Airbyte | **Conceptual** — no code in repo |

Only the Apps Script trigger exists in this repository. Prefect, Airflow, and Airbyte are listed as architectural alternatives for teams that need broader scheduling and connector coverage.

## 6. Data processing and transformation

- **SQL transformations** — **Template**. Follower growth, content summaries, monthly breakdowns, period-vs-baseline deltas (`projects/04-competitor-benchmarking/sql/`), plus shared snippets (`shared/sql/snippets/`).
- **Cleaning and enrichment** — **Demonstrated**. Timezone normalization to `Asia/Jakarta`, dedupe by `(account_username, content_id, content_url)`, KOL tiering (`categorize_kol_tier`), rule-based content classification.
- **KPI calculation** — **Demonstrated**. Median / P75 / P90 baselines and projections in `projects/05-social-media-reporting/src/kpi_calculator.py`, covered by unit tests.
- **Social listening processing** — **Demonstrated** on synthetic mentions: query building, noise removal, topic and sentiment summaries.
- **Report summary tables** — **Demonstrated**. Deck-ready summary sheets via `excel_exporter.py`.

## 7. Business intelligence

| Surface | Status | Notes |
|---|---|---|
| Excel workbooks | **Demonstrated** | Generated by demo notebooks into `outputs/`; safe samples in `examples/sample-outputs/` |
| Google Sheets report workbooks | **Template** | Four-layer structure in `projects/05-social-media-reporting/spreadsheet/raw_working_summary_structure.md` |
| Tableau | **Conceptual** | No workbook or connection in repo |
| Looker | **Conceptual** | No LookML or connection in repo |
| Brand-specific reporting | **Conceptual** | Sample data uses fictional brands (`Brand A`, `Competitor 1`) only |

## 8. Reporting automation

- **Google Sheets + Apps Script daily refresh** — **Implemented script / Template**. Daily trigger, lock protection, manual column preservation, menu and test helpers in `Code.gs`.
- **Metricool formatter** — **Demonstrated**. Normalizes X and Facebook exports into master tables.
- **KPI calculator** — **Demonstrated**. Distribution statistics and projections.
- **QA checklists** — **Documented**. `docs/05-quality-control.md` and the pre-deck QA list in project 05.
- **Manual label preservation** — **Implemented design rule**. Labels sit to the right of the DB column range; documented in project 01.

## 9. AI-powered insights

All items in this layer are **Conceptual / proposed**; no AI, n8n, AnyCross, or Lark Chat code exists in this repository.

Proposed flow:

```text
Reporting-ready dataset (ClickHouse / Sheets)
  → Daily KPI insights generated by an AI agent / LLM
  → n8n (or AnyCross) orchestrates the workflow
  → JSON payload → Chat Card → Lark Chat notification
```

Design intent: keep the AI layer downstream of the deterministic KPI layer. Numbers come from tested SQL/Python; the AI layer only summarizes and routes them. Any future implementation must keep credentials in environment variables or Script Properties and must not send raw client data to third-party models without approval.

## 10. Data quality and security considerations

**Data quality**

- Timezone `Asia/Jakarta`; end date exclusive; period and cut-off written on every report (`docs/03-metric-definitions.md`, `docs/05-quality-control.md`).
- Deduplicate on `(account_username, content_id, content_url)`; retain `scrape_log` and `failed_urls`.
- Private-table snapshots use the latest `timestamp`; never mix IG public `video_views` with IG private `media_reach`.
- Manual labels validated before deck; summary numbers cross-checked across sheets, charts, and narrative.
- Every demo runs on synthetic data, so tests are deterministic and offline.

**Security and confidentiality**

- ClickHouse credentials live only in Apps Script Script Properties or local env vars.
- Cookies/session files are local and gitignored; `.env`, `*token*`, `*cookie*`, `*credential*`, `secrets/` are ignored.
- Real exports go to `outputs/` or `raw_data/`, both gitignored.
- No client names, real handles, costs, raw mentions, production schemas, or endpoints are published.
- The original internal architecture screenshot is not included in this repository; this diagram was redrawn from generic concepts.

**NDA / IP note.** The architecture's *pattern* (sources → warehouse → consumption) is industry-standard. The internal labels (Lark Base, AnyCross, Chat Card, brand-specific tooling) are generic product names, not client identifiers. Publication is still a judgment call for the repository owner: confirm with the employer/client that naming these tools in a portfolio is acceptable before merging this branch to `main`. A portfolio disclaimer is not a substitute for publication authorization.

## 11. Technology stack

| Layer | Implemented / demonstrated | Conceptual / proposed |
|---|---|---|
| Ingestion | ClickHouse HTTP API (Apps Script, Python), CSV batch inputs | Public/competitor APIs, Lark Base |
| Orchestration | Google Apps Script time-driven trigger + `LockService` | Prefect, Astronomer / Airflow, Airbyte |
| Storage | ClickHouse Cloud (SQL templates) | Lark Base as categorical store |
| Processing | SQL (ClickHouse dialect), Python (pandas, numpy) | — |
| Reporting | Google Sheets, Excel (openpyxl), Metricool formatter | Lark Base, Lark Dashboard |
| BI | Excel summary workbooks | Tableau, Looker, brand-specific views |
| Automation | Apps Script, n8n-style workflow described only conceptually | n8n, AnyCross, Chat Card, Lark Chat notifications |
| AI | — | AI Agent, LLM-based daily KPI insights |

## 12. Existing project mapping

| Project | Architecture layer | Role in the architecture |
|---|---|---|
| 01 — Database to Spreadsheet Automation | Ingestion → Reporting automation | Scheduled pull from ClickHouse into report workbooks with label-safe writes |
| 02 — Social Media Scraping | Data sources → Processing | Public platform collection templates, standard schema, dedupe, classifier |
| 03 — Social Listening | Data sources → Processing → BI | Mention analysis workflow and synthetic demo outputs |
| 04 — Competitor Benchmarking | Warehouse processing | SQL templates for follower growth, content summaries, baseline deltas |
| 05 — Social Media Reporting | Processing → BI | Metricool formatter, KPI calculator, report summary tables, workbook structure |
| 06 — KOL Campaign Analysis | Processing → BI | Link-based KOL metrics, tiering, phase/activation breakdowns, Excel report |

## 13. Implementation status

| Component | Status | Evidence |
|---|---|---|
| ClickHouse SQL templates (own content, followers, competitor) | Template | `projects/01-.../sql/`, `projects/04-.../sql/` |
| Apps Script ClickHouse → Google Sheets pipeline | Implemented script | `projects/01-.../apps-script/Code.gs` |
| Python ClickHouse client | Template | `projects/01-.../clickhouse_client.py` |
| Platform scrapers (TikTok, IG, YouTube, X) | Template | `projects/02-.../src/` |
| Rule-based content classifier | Implemented | `projects/02-.../src/classifier.py` |
| Shared helpers, synthetic data, Excel exporter | Implemented + tested | `shared/python/`, `tests/test_helpers.py` |
| Demo notebooks (9) | Demonstrated on synthetic data | `projects/*/notebooks/`, `tests/run_notebooks.py` |
| Social listening workflow | Demonstrated | `projects/03-.../` |
| Competitor benchmarking summaries | Demonstrated | `projects/04-.../` |
| Metricool formatter + KPI calculator + report summary | Demonstrated | `projects/05-.../` |
| KOL campaign analysis | Demonstrated | `projects/06-.../` |
| Lark Base / Lark Dashboard | Conceptual | Not in repo |
| Tableau / Looker / brand-specific reporting | Conceptual | Not in repo |
| Prefect / Astronomer / Airflow / Airbyte | Conceptual | Not in repo |
| Daily KPI insights, AI Agent, n8n, AnyCross, JSON payload, Chat Card, Lark Chat | Conceptual | Not in repo |

## 14. Future improvement opportunities

1. Add an orchestration layer (Prefect, Airflow, or Airbyte) if ingestion grows beyond a single daily trigger.
2. Materialize daily KPI aggregates as ClickHouse tables or views so BI tools query reporting-ready data directly.
3. Add a warehouse-side labelling table with a stable key to replace manual sheet columns.
4. Publish BI dashboards (Tableau or Looker) against the reporting-ready datasets.
5. Implement the AI insight layer downstream of tested KPI outputs, with approval and data-handling controls.
6. Add schema and freshness checks to the daily job, plus alerting on failed jobs.

---

See also: [`01-overview.md`](01-overview.md), [`02-data-sources.md`](02-data-sources.md), [`04-reporting-workflow.md`](04-reporting-workflow.md).
