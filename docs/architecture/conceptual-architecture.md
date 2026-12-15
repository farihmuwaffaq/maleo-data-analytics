# Conceptual Architecture — Enterprise Reference

Generic, independently designed reference. No client names, credentials, internal endpoints, or real data.

![Conceptual architecture](assets/conceptual-architecture.svg)

PNG fallback: [`assets/conceptual-architecture.png`](assets/conceptual-architecture.png)
Editable source: [`assets/conceptual-architecture.mmd`](assets/conceptual-architecture.mmd)

## Layers

| Layer | Responsibility | Status in this repository |
|---|---|---|
| 1 · Data sources | Performance data (platforms, aggregator/public APIs, competitor, e-commerce, social commerce) + categorical data (content metadata, creative attributes, product metadata, labelling, spreadsheet, content DB) | Synthetic equivalents implemented; live connectors conceptual |
| 2 · Data ingestion | Python, REST API, spreadsheet connector, web scraping, CSV/JSON, DB connector, incremental extraction, batch, scheduling, retry, rate limits | CSV batch + Python implemented; REST/API and scheduling templates |
| 3 · Orchestration | Prefect, Airflow, Astronomer, Airbyte, n8n, cron | Local pipeline runner + GitHub Actions implemented; external orchestrators conceptual |
| 4 · Data warehouse | ClickHouse analytical warehouse, medallion layers (Bronze/Silver/Gold) | DuckDB local implementation + ClickHouse DDL provided |
| 5 · Transformation | SQL + Python transforms, cleaning, standardisation, dedupe, enrichment, KPI calculation, daily/weekly/monthly aggregation | Implemented in `src/` and `pipelines/` |
| 6 · Data quality | Schema validation, null/duplicate checks, referential integrity, freshness, reconciliation, logging, DQ report | Implemented (`src/validation/quality.py`) |
| 7 · Data consumption | Google Sheets, Looker Studio, Tableau, Lark Dashboard, Streamlit, reports, notebooks | Streamlit dashboards + Excel/Sheets templates implemented; BI tools conceptual |
| 8 · AI & automation | Daily KPI aggregation, n8n workflow, AI agent, insight generation, anomaly detection, recommendations, JSON payload, chat card/notification | Rule-based insight generator + JSON schema implemented; LLM/n8n/Lark connectors conceptual |

## Architectural decisions

1. **Single analytical warehouse path** — local DuckDB mirrors the ClickHouse medallion design so the demo runs anywhere; the ClickHouse DDL in `sql/ddl/clickhouse_schema.sql` is the production reference.
2. **Ratio-of-sums everywhere** — no averages of averages; all KPI ratios are computed from summed numerators/denominators in `src/metrics/kpi.py`.
3. **Star schema with explicit grain** — one row per content per date in `fact_content_performance`; ads separated into `fact_ad_spend`; daily aggregates are derived and not re-joined to content-level facts without grouping.
4. **Rule-based insights first, LLM optional** — the deterministic generator is the source of truth; an LLM rewrite hook only reformats text.
5. **Synthetic-by-default** — every runnable artefact uses `src/synthetic/generator.py` with fixed seeds; no live credentials needed for tests or CI.

## See also

- Implementation architecture: [`implementation-architecture.md`](implementation-architecture.md)
- Data model: [`../data-model/star-schema.md`](../data-model/star-schema.md)
- Metrics: [`../metrics/kpi-framework.md`](../metrics/kpi-framework.md)
