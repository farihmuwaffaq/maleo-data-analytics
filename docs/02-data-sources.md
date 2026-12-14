# 02 — Data Sources

Anonymized description of the data sources this portfolio is designed around.

| Source | Type | Used by | Notes |
|---|---|---|---|
| ClickHouse Cloud | Database | Project 01, 04 | Social tables: `ig_*`, `tt_*`, `x_*`, `yt_*` |
| Google Sheets | Spreadsheet | Project 01, 05 | Report workbooks + automation targets |
| Metricool | Export CSV | Project 05 | X/Twitter and Facebook posts/reels |
| KOL link list | Excel/CSV | Project 06 | Post URLs grouped by phase, activation, tier |
| Public platforms | Web | Project 02 | TikTok, Instagram, YouTube, X |
| Social listening tool | Export / screenshots | Project 03 | e.g. Sprinklr; not included in repo |

## ClickHouse table groups

| Table | Platform | Visibility |
|---|---|---|
| `ig_followers` | Instagram | public + private snapshots |
| `ig_content_public` | Instagram | public content |
| `ig_content_private` | Instagram | own/private content |
| `tt_channel_public` | TikTok | public channel snapshots |
| `tt_content_public` | TikTok | public content |
| `tt_content_private` | TikTok | own/private content |
| `x_followers`, `x_content_private` | X | private |
| `yt_channel_private` | YouTube | private |

## Credential handling

- ClickHouse credentials live only in Apps Script **Script Properties** (production) or local environment variables (Python testing).
- Cookies/session files are stored locally and are gitignored.
- No real client handles, raw exports, costs, or stakeholder data are stored in this repository.
