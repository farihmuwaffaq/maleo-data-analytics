# KOL Campaign Output Schema

## Output workbook sheets

| Sheet | Content |
|---|---|
| `raw_scrape` | Every input row with scrape status and metrics |
| `failed_urls` | URLs that failed to scrape + error notes |
| `summary_by_phase` | Aggregated by campaign phase |
| `summary_by_activation` | Aggregated by activation |
| `summary_by_tier` | Aggregated by KOL tier |
| `summary_by_platform` | Aggregated by Instagram vs TikTok |
| `top_content_by_views` | Highest views |
| `top_content_by_er` | Highest ER by views |
| `least_content_by_views` | Lowest views |
| `least_content_by_er` | Lowest ER by views |
| `deck_ready_kpi` | Compact KPI table for slides |

## Columns in `raw_scrape`

Input columns plus:
`engagement_total`, `er_by_views`, `cpv`, `cpe`, `scrape_status`, `scrape_notes`.

## Metric definitions

| Metric | Definition |
|---|---|
| Total Engagement | likes + comments + shares + saves |
| ER by Views | engagement_total / views |
| CPV | cost / views |
| CPE | cost / engagement_total |
| Tier | Nano <10K, Micro 10K–99K, Macro 100K–999K, Mega ≥1M |

## QA checklist

- No blank, duplicate, or non-post URLs.
- Phase, activation, tier, platform labels consistent.
- Failed URLs reviewed separately from successful rows.
- Cost and tier validated with KOL team.
- Engagement/ER/CPV/CPE formulas consistent across sheets.
- Outlier views checked (ads vs organic).
- Sensitive cost data not shown in external deck if not needed.
