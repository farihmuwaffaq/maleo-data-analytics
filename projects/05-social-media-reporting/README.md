# 05 — Social Media Reporting

Data preparation and formatting utilities for monthly and campaign reports.

## Files

| Path | Purpose |
|---|---|
| `src/metricool_formatter.py` | Format Metricool X and Facebook exports into master tables |
| `src/kpi_calculator.py` | KPI distribution (median/P75/P90/std) and projection |
| `spreadsheet/raw_working_summary_structure.md` | 4-layer workbook structure and QA |
| `spreadsheet/kpi_calculator_formulas.md` | Spreadsheet formulas cheatsheet |
| `notebooks/01_demo_metricool_formatter.ipynb` | Runnable demo: X + Facebook formatting |
| `notebooks/02_demo_kpi_calculator.ipynb` | Runnable demo: KPI summary + projection |
| `notebooks/03_demo_report_summary.ipynb` | Runnable demo: summary tables for deck |

## Report workflow (summary)

1. Lock period and cut-off date.
2. Refresh raw sheets (Apps Script automation).
3. Copy period rows into working sheets; keep manual labels to the right.
4. Copy performance formulas; verify lookup keys.
5. Format Metricool X/Facebook CSVs with the formatter.
6. Build KPI sheets (median baseline, P75 target, P90 stretch).
7. Pull competitor data (project 04 SQL).
8. Generate summary tables, QA numbers, write insights.

## QA before deck

- All sheets populated, no dates outside period.
- Labels complete (EP, Campaign_Name, Campaign_Phase).
- Reach/views/impressions/engagement/ER consistent across sheets and charts.
- MoM/KPI percentages checked.
- Narrative: what happened, why, impact, next step.
