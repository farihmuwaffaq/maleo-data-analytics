# 01 — Database to Spreadsheet Automation

Automated pipeline from ClickHouse Cloud to Google Sheets using Apps Script HTTP API + a daily time-driven trigger.

## Problem

Report workbooks need fresh social media data daily. Manual exports are slow, error-prone, and overwrite analyst-maintained label columns.

## Solution

- Apps Script reads ClickHouse credentials from **Script Properties** (never hardcoded).
- Queries run via ClickHouse HTTP API with `FORMAT JSON`.
- Results are written into designated tabs; only the DB column range is cleared, so manual columns to the right survive updates.
- One master function (`daily_update_all_social`) runs all jobs under `LockService`, scheduled daily at ~09:30 WIB.

## Files

| Path | Purpose |
|---|---|
| `apps-script/Code.gs` | Full runnable script (helpers, job runner, tests, trigger setup, menu) |
| `apps-script/config.js` | Constants and property keys |
| `apps-script/jobs.template.js` | Job definition templates with placeholders |
| `sql/*.sql` | Standalone query templates per job |

## Setup

1. Open the target Google Sheet → **Extensions → Apps Script**.
2. Paste `Code.gs` into `Code.gs`. Save.
3. **Project Settings → Script Properties**, add:
   - `CH_HOST` (host only, no `https://`)
   - `CH_DB`
   - `CH_USER`
   - `CH_PASS`
   - `CH_HTTP_PORT` (`8443`, fallback `443`)
4. Run `test_clickhouse_connection()` → authorize → check `connection_test` tab shows `ok = 1`.
5. Run `test_first_job_only()` → confirm one sheet populated.
6. Run `daily_update_all_social()` → confirm all sheets populated.
7. Run `create_daily_trigger_0930_wib_all()` once → verify trigger under **Triggers**.

## Safety rules

- Manual columns (labels, paid metrics) must be placed **to the right** of DB columns.
- Never commit `CH_PASS` or any credential. Keep real configs in Script Properties only.
- One trigger only, pointing to `daily_update_all_social`.

## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| `CH config belum lengkap` | Script Properties missing | Fill all required keys |
| HTTP 401 | Wrong user/password | Recheck `CH_USER`, `CH_PASS` |
| HTTP 403 | Permission or IP rule | Check ClickHouse user permissions |
| HTTP 404 | Wrong host/port/db | Recheck `CH_HOST`, `CH_DB`, `CH_HTTP_PORT` |
| Empty sheet | Valid query, no matching data | Check handle, date range, timestamp |
| Manual columns lost | Columns placed inside DB range | Move manual columns right of DB columns |
| Duplicate updates | Multiple triggers | Delete old triggers, recreate |
