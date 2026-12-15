# AI Daily Insights Automation

Rule-based daily KPI insight generator with an optional LLM rewrite hook. The deterministic generator is the source of truth: **all numbers come from the analytical pipeline**, and the LLM layer (when configured) only rewrites `observations` and `recommendations` text.

## Files

| File | Purpose |
|---|---|
| `insights/generate_insights.py` | `generate_daily_insight(fact, p07, p09)`, `format_chat_card(insight)`, `optional_llm_rewrite(insight)` |
| `insights/prompt.md` | Prompt contract for the optional LLM rewrite |
| `insights/schema.json` | JSON Schema for the insight payload (`maleo.daily_kpi_insight/1.0`) |
| `insights/n8n_workflow.json` | Importable n8n workflow template (schedule → run pipeline → read insight → format chat card → webhook) |
| `examples/example_daily_insight.json` | Real output from the last local pipeline run |
| `validate_example.py` | Validates the example payload against the schema and checks numbers are consistent |

## Payload shape

See `insights/schema.json`. Required fields: `schema`, `generated_at`, `reporting_period`, `source_of_truth`, `observations`, `metrics`, `anomaly`, `top_content_by_gmv`, `underperforming_products`, `funnel_overview`, `recommendations`, `interpretation_disclaimer`, `limitations`.

## Behavior

1. Select the latest date in the fact table and compare against previous day and same period a week earlier.
2. Compute day-over-day and week-over-week for views, GMV, orders, product clicks, engagement.
3. Anomaly detection: z-score of latest daily GMV vs trailing 30 days; flag if `|z| >= 3`.
4. Pull top 3 content by GMV, bottom 3 products by click-to-order rate, funnel overview from project 09.
5. Rule-based recommendations (click-to-order weaker than CTR, impression coverage < 0.4, low-converting products).
6. Optional `OPENAI_API_KEY` → LLM rewrites text only; on any error falls back to rule-based output.

## Run

```powershell
python pipelines/run_pipeline.py --scale small
python automation/validate_example.py
```

## Not claimed

Live LLM generation, chat delivery (Lark/AnyCross), and n8n execution are **not verified** in this environment. The n8n file is a template export; the chat card is a generic payload shape, not a sent message.
