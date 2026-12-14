# Spreadsheet Workbook Structure — Raw → Working → KPI → Summary

Four-layer structure that keeps manual labels safe from automated DB overwrites.

## Layer 1 — Raw/update sheets

Filled by Apps Script (see project 01). Never edit manually.

| Sheet | Source |
|---|---|
| `update_own_ig_db` | `ig_content_private` latest snapshot |
| `update_own_tiktok_db` | `tt_content_private` latest snapshot |
| `ig_followers` | `ig_followers` |
| `tt_followers` | `tt_channel_public` |
| `update_facebook` | Metricool Facebook formatter output |
| `update_twitter` | Metricool X formatter output |

## Layer 2 — Working/master sheets

Combine raw data with **manual columns placed to the right** of DB columns:
`EP`, `Campaign_Name`, `Campaign_Phase`, `Campaign_Media`, `Ads_Or_Not`.

| Sheet | Lookup key | Join to |
|---|---|---|
| `instagram` | `shortcode` (col G) | `update_own_ig_db` |
| `tiktok` | `media_permalink` (col D) | `update_own_tiktok_db` |
| `facebook` | `content_id` | formatter output |
| `twitter` | `content_id` | formatter output |

## Layer 3 — KPI calculator sheets

`kpi_own_ig`, `kpi_own_tiktok`: average, median, P75, P90, std dev, projected KPI.

## Layer 4 — Summary/dashboard sheets

`summary`, `dashboard`: pivot/chart-ready aggregates.

## Naming convention

| Type | Name |
|---|---|
| Raw DB pull | `update_[platform]` or `test_update_[platform]` |
| Working sheet | `[platform]` |
| Follower sheet | `[platform]_followers` |
| KPI sheet | `kpi_[scope]_[platform]` |
| Summary | `summary` |
| Dashboard | `dashboard` |

## QA checklist

- [ ] Manual columns are to the right of DB columns before running Apps Script.
- [ ] Row count in `update_*` looks sane; headers unchanged.
- [ ] Lookup keys (`shortcode`, `media_permalink`, `content_id`) not blank, not duplicated.
- [ ] Formulas filled down to all active rows.
- [ ] ER uses `IFERROR` / zero-denominator guard.
- [ ] Paid and organic metrics are separated before totals.
- [ ] KPI uses median baseline, P75 target, P90 stretch.
- [ ] README tab + formula notes exist for the next analyst.
