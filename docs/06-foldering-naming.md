# 06 — Folder & Naming Conventions

## Repository folders

| Folder | Purpose |
|---|---|
| `docs/` | Cross-project documentation |
| `projects/` | One folder per capability/use case |
| `shared/python/` | Reusable helpers, config, synthetic data |
| `shared/sql/` | SQL conventions, snippets |
| `shared/apps-script/` | Shared Apps Script notes |
| `shared/spreadsheet/` | Shared spreadsheet conventions |
| `examples/` | Anonymized sample inputs and outputs |
| `tests/` | Unit tests and notebook runner |

## Project folder pattern

```text
projects/<NN>-<name>/
├── README.md
├── README.id.md
├── src/ or sql/ or apps-script/
├── notebooks/      (runnable demos)
└── output_schema.md / workflow/
```

## File naming — reports

| Type | Pattern | Example |
|---|---|---|
| Monthly input spreadsheet | `Brand_Month_Year` | `BrandA_April_2026` |
| Campaign input spreadsheet | `Brand_Campaign_Year` | `BrandA_Valentine_2026` |
| Metricool X raw | `twitter-posts_YYYY-MM-DD_YYYY-MM-DD.csv` | |
| Formatted X | `twitter_master_table_YYYY-MM-DD_YYYY-MM-DD.csv` | |
| Metricool FB posts | `facebook-posts_YYYY-MM-DD_YYYY-MM-DD.csv` | |
| Formatted FB | `facebook_content_combined_YYYY-MM-DD_YYYY-MM-DD.csv` | |
| KOL input | `brand_campaign_kol_links_yyyymmdd.xlsx` | |
| KOL output | `brand_campaign_kol_performance_result_yyyymmdd.xlsx` | |
| Deck draft | `Brand_Campaign_Report_Draft_v01.pptx` | |
| Deck final | `Brand_Campaign_Report_Final_yyyymmdd.pptx` | |

## Sheet naming (spreadsheet)

| Type | Naming |
|---|---|
| Raw DB pull | `update_[platform]` or `test_update_[platform]` |
| Working sheet | `[platform]` |
| Follower sheet | `[platform]_followers` |
| KPI sheet | `kpi_[scope]_[platform]` |
| Summary / dashboard | `summary`, `dashboard` |

## Git hygiene

- `outputs/` and `raw_data/` are gitignored; only `examples/sample-outputs/` is committed.
- Never commit credentials, cookies, or client data.
- Anonymize handles (`brand_a_id`, `competitor_1_id`) in any committed sample.
