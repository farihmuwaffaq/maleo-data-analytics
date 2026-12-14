# 06 — KOL Campaign Analysis

Link-based KOL performance scraping and campaign summary: phase, activation, tier, platform, ER, CPV, CPE, best/least content.

## Files

| Path | Purpose |
|---|---|
| `input_template/kol_links_template.csv` | Standard input columns for KOL links |
| `src/kol_scraper.py` | Normalize links, compute metrics and summaries |
| `notebooks/01_demo_kol_campaign_analysis.ipynb` | Runnable demo: synthetic KOL data → full Excel report |
| `output_schema.md` | Output sheets and metric definitions |

## Input columns

`campaign_name, phase, activation, platform, kol_name, username, tier, content_url, content_label, cost, boosting_status, notes`

Required: `content_url`, `campaign_name`, `phase`.
Recommended: `tier`, `activation`, `cost`, `boosting_status`.

## Metrics

| Metric | Formula |
|---|---|
| Total Engagement | likes + comments + shares + saves |
| ER by Views | engagement / views |
| ER by Reach | engagement / reach (when available) |
| CPV | cost / views |
| CPE | cost / engagement |
| Tier | Nano <10K, Micro 10K–99K, Macro 100K–999K, Mega ≥1M |

## Output sheets

`raw_scrape`, `failed_urls`, `summary_by_phase`, `summary_by_activation`, `summary_by_tier`, `summary_by_platform`, `top_content_by_views`, `top_content_by_er`, `least_content_by_views`, `least_content_by_er`, `deck_ready_kpi`.

## Notes

- Live scraping needs TikTok cookies / IG session; keep those local and gitignored.
- Cost data can be sensitive — do not publish real cost in external decks.
- Demo notebook uses synthetic data and runs offline.
