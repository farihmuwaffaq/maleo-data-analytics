# Shared Apps Script Patterns

The full runnable script lives in `projects/01-database-to-spreadsheet-automation/apps-script/Code.gs`.

## Patterns worth reusing

- **Credentials from Script Properties** — never hardcode host/user/password.
- **ClickHouse HTTP API** — POST SQL with `FORMAT JSON`; parse `meta` + `data`.
- **DB-range-only clearing** — clear columns `1..dbCols`, leave manual columns to the right.
- **LockService** — prevent overlapping trigger runs.
- **Single master function** — one trigger points to `daily_update_all_social`.
- **Testing functions** — `test_clickhouse_connection`, `test_first_job_only`.
- **Custom menu** — `onOpen` adds a "Maleo Update" menu for manual runs.
