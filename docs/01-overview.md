# 01 — Portfolio Overview

This repository is an end-to-end data analytics portfolio for social media reporting, campaign measurement, social listening, competitor benchmarking, and workflow automation.

## What it demonstrates

```text
Data source (ClickHouse / public platform / KOL link list / Metricool CSV)
→ Extraction (SQL templates / scrapers / Apps Script)
→ Cleaning & enrichment (timezone, dedupe, labels, tiering)
→ Automation (ClickHouse → Google Sheets daily)
→ KPI calculation (median / P75 / P90 / projection)
→ Social listening (query, noise removal, topic, sentiment)
→ Report-ready output (Excel / summary tables / deck input)
```

## Capability map

| Capability | Project |
|---|---|
| Database → Spreadsheet automation | `projects/01-database-to-spreadsheet-automation` |
| Social media scraping & flattening | `projects/02-social-media-scraping` |
| Social listening workflow | `projects/03-social-listening` |
| Competitor benchmarking (SQL) | `projects/04-competitor-benchmarking` |
| Reporting data prep & formatting | `projects/05-social-media-reporting` |
| KOL campaign analysis | `projects/06-kol-campaign-analysis` |

## Design principles

- Reusable templates over one-off scripts.
- Credentials and client data never in git.
- Standard metric definitions across every project.
- Timezone `Asia/Jakarta`, exclusive end dates.
- Every non-trivial project has a runnable demo with synthetic data.

## Demo mode

All notebooks run offline on synthetic data from `shared/python/synthetic.py`. This makes the repo reviewable and testable without access to internal databases or client accounts.

Live scraping and database queries are supported by code templates, but require local credentials/cookies that stay gitignored.
