# Dashboards

Streamlit app reading the local DuckDB warehouse (`analytics_small.duckdb`, rebuilt on first run from `data/synthetic/small`).

## Pages

| Page | Focus | Key visuals |
|---|---|---|
| Executive Overview | Portfolio-level KPIs | 10 KPI cards, GMV & revenue trend, revenue by brand/pillar, top content table |
| Social Commerce | Commerce performance | Daily/weekly GMV, revenue vs refunds, CTR vs click-to-order scatter, GPM histogram, paid vs organic, product table |
| Creative Intelligence | Creative associations | GPM by pillar, duration vs completion, tonality vs CTR, template vs GPM, pillar × template heatmap |
| Marketing Funnel | Aggregate funnel proxy | Funnel chart, step conversion cards, breakdown table, median-split segments |
| Pipeline Monitoring | Data quality & performance | 13 DQ checks, pipeline timings, warehouse tables |

## Filters (sidebar)

Date range · Brand · Platform · Product category · Content pillar · Content type · Campaign · Organic/Paid.

Every page shows a synthetic-data caption. No real client data is loaded.

## Run

```powershell
streamlit run dashboards/app.py
```

Deep link: `http://localhost:8501/?page=Creative%20Intelligence`

## Screenshots

Rendered from the running app with headless Chrome (1600×1200):

- `screenshots/executive.png`
- `screenshots/social-commerce.png`
- `screenshots/creative-intelligence.png`
- `screenshots/marketing-funnel.png`
- `screenshots/pipeline-monitoring.png`
