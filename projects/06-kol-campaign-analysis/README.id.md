# 06 — KOL Campaign Analysis

Scraping performa KOL berbasis link dan summary campaign: phase, activation, tier, platform, ER, CPV, CPE, best/least content.

## File

| Path | Fungsi |
|---|---|
| `input_template/kol_links_template.csv` | Kolom input standar untuk link KOL |
| `src/kol_scraper.py` | Normalisasi link, hitung metrik dan summary |
| `notebooks/01_demo_kol_campaign_analysis.ipynb` | Demo runnable: data KOL sintetis → Excel report lengkap |
| `output_schema.md` | Sheet output dan definisi metrik |

## Kolom input

`campaign_name, phase, activation, platform, kol_name, username, tier, content_url, content_label, cost, boosting_status, notes`

Wajib: `content_url`, `campaign_name`, `phase`.
Disarankan: `tier`, `activation`, `cost`, `boosting_status`.

## Metrik

| Metrik | Formula |
|---|---|
| Total Engagement | likes + comments + shares + saves |
| ER by Views | engagement / views |
| ER by Reach | engagement / reach (jika tersedia) |
| CPV | cost / views |
| CPE | cost / engagement |
| Tier | Nano <10K, Micro 10K–99K, Macro 100K–999K, Mega ≥1M |

## Sheet output

`raw_scrape`, `failed_urls`, `summary_by_phase`, `summary_by_activation`, `summary_by_tier`, `summary_by_platform`, `top_content_by_views`, `top_content_by_er`, `least_content_by_views`, `least_content_by_er`, `deck_ready_kpi`.

## Catatan

- Scraping live butuh cookies TikTok / sesi IG; simpan lokal dan gitignored.
- Data cost bisa sensitif — jangan publish cost asli di deck eksternal.
- Notebook demo memakai data sintetis dan jalan offline.
