# Shared Assets

Reusable code and conventions used across projects.

| Folder | Content |
|---|---|
| `python/` | `helpers.py` (timezone, parsing, tiering), `excel_exporter.py`, `config.py`, `synthetic.py` |
| `sql/` | Placeholder conventions, table map, snippets |
| `apps-script/` | Notes on shared Apps Script patterns (full script in project 01) |
| `spreadsheet/` | Standard column map and formula cheatsheet |

## Python usage

```python
from shared.python.helpers import clean_text, categorize_kol_tier, parse_publish_datetime
from shared.python.excel_exporter import export_report_excel
from shared.python import synthetic
```

## Environment variables (optional, live mode only)

| Variable | Purpose |
|---|---|
| `MALEO_DEMO_MODE` | `1` (default) = synthetic data, `0` = live |
| `MALEO_OUTPUT_DIR` | Override output directory (default `outputs/`) |
| `CH_HOST`, `CH_DB`, `CH_USER`, `CH_PASS`, `CH_HTTP_PORT` | ClickHouse connection for local testing |
