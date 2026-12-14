# 05 — Social Media Reporting

Utilitas persiapan data dan formatting untuk monthly report dan campaign report.

## File

| Path | Fungsi |
|---|---|
| `src/metricool_formatter.py` | Format export Metricool X dan Facebook ke master table |
| `src/kpi_calculator.py` | Distribusi KPI (median/P75/P90/std) dan proyeksi |
| `spreadsheet/raw_working_summary_structure.md` | Struktur workbook 4 layer dan QA |
| `spreadsheet/kpi_calculator_formulas.md` | Cheatsheet formula spreadsheet |
| `notebooks/01_demo_metricool_formatter.ipynb` | Demo runnable: formatting X + Facebook |
| `notebooks/02_demo_kpi_calculator.ipynb` | Demo runnable: summary KPI + proyeksi |
| `notebooks/03_demo_report_summary.ipynb` | Demo runnable: tabel summary siap deck |

## Workflow report (ringkas)

1. Kunci periode dan tanggal cut-off.
2. Refresh sheet raw (otomasi Apps Script).
3. Copy baris periode ke working sheet; kolom manual tetap di kanan.
4. Copy formula performa; cek lookup key.
5. Format CSV Metricool X/Facebook dengan formatter.
6. Bangun sheet KPI (median baseline, P75 target, P90 stretch).
7. Tarik data kompetitor (SQL project 04).
8. Buat tabel summary, QA angka, tulis insight.

## QA sebelum deck

- Semua sheet terisi, tidak ada tanggal di luar periode.
- Label lengkap (EP, Campaign_Name, Campaign_Phase).
- Reach/views/impressions/engagement/ER konsisten antar sheet dan chart.
- Persentase MoM/KPI dicek.
- Narasi: apa yang terjadi, kenapa, dampak, next step.
