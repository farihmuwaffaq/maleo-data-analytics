# Maleo Data Analytics Portfolio

Portfolio data analytics social media end-to-end: scraping, social listening, otomasi database ke spreadsheet, benchmark kompetitor, persiapan reporting, dan analisis campaign KOL.

> [English](README.md) | **Bahasa Indonesia**

---

## Arsitektur sistem

Referensi konseptual end-to-end tentang bagaimana sumber data, ClickHouse Cloud, dan permukaan konsumsi bekerja bersama. Kapabilitas yang sudah diimplementasikan dan integrasi usulan diberi label terpisah.

![Arsitektur sistem](docs/assets/system-architecture.svg)

**Ringkasan arsitektur**

| Layer | Implemented / didemonstrasikan | Conceptual / usulan |
|---|---|---|
| **Sumber data** | Metricool, platform publik, metadata/pelabelan konten, list link KOL | Lark Base, API publik & kompetitor |
| **Data warehouse** | ClickHouse HTTP API, ingesti Apps Script, pemrosesan SQL, agregasi KPI harian | Instance warehouse penuh tidak dibundel |
| **Orkestrasi** | Trigger harian Apps Script + `LockService` | Prefect, Astronomer / Airflow, Airbyte |
| **Konsumsi data** | Google Sheets, Excel/openpyxl, otomasi reporting, kalkulator KPI | Lark Base, Lark Dashboard, Tableau, Looker, AI Agent, n8n, AnyCross, Lark Chat |

Untuk deskripsi arsitektur lengkap, lihat [`docs/07-system-architecture.id.md`](docs/07-system-architecture.id.md).

## Yang ditunjukkan repository ini

```text
Sumber data (ClickHouse, platform publik, list link KOL, CSV Metricool)
  → Ekstraksi (template SQL, scraper, Apps Script)
  → Cleaning & enrichment (timezone, dedupe, label, tiering)
  → Otomasi (ClickHouse → Google Sheets job harian)
  → Perhitungan KPI (median / P75 / P90 / proyeksi)
  → Social listening (query, buang noise, topik, sentimen)
  → Output siap report (workbook Excel, tabel summary, input deck)
```

## Project

| # | Project | Yang ditunjukkan | Demo runnable |
|---|---|---|---|
| 01 | [Otomasi Database → Spreadsheet](projects/01-database-to-spreadsheet-automation/) | Apps Script + ClickHouse HTTP API, trigger harian, kolom manual aman | Template SQL + Apps Script |
| 02 | [Social Media Scraping](projects/02-social-media-scraping/) | Scraper TikTok/IG/YouTube/X, schema standar, dedupe, summary | 3 notebook |
| 03 | [Social Listening](projects/03-social-listening/) | Desain query, buang noise, summary sentimen & topik | 1 notebook |
| 04 | [Competitor Benchmarking](projects/04-competitor-benchmarking/) | SQL follower growth & benchmark konten | 1 notebook |
| 05 | [Social Media Reporting](projects/05-social-media-reporting/) | Formatter Metricool X/Facebook, kalkulator KPI, workbook 4 layer | 3 notebook |
| 06 | [KOL Campaign Analysis](projects/06-kol-campaign-analysis/) | Metrik KOL berbasis link: ER, CPV, CPE, breakdown phase/tier | 1 notebook |

## Stack teknologi

| Kapabilitas | Implemented / didemonstrasikan | Conceptual / usulan |
|---|---|---|
| Orkestrasi | Trigger Apps Script berbasis waktu + `LockService` | Prefect, Astronomer / Airflow, Airbyte |
| Data warehouse | Template SQL ClickHouse Cloud + ingesti HTTP API | Lark Base sebagai penyimpanan kategorikal |
| Ekstraksi data | Scraper Python, template SQL, klien HTTP Apps Script | API publik & kompetitor |
| Pemrosesan | Python (pandas, numpy), SQL (dialek ClickHouse) | — |
| Reporting | Google Sheets, Excel (openpyxl), formatter Metricool | Lark Base, Lark Dashboard |
| Business intelligence | Workbook summary Excel | Tableau, Looker, tampilan spesifik brand |
| AI / otomasi workflow | — | Insight KPI harian, AI Agent, LLM, n8n, AnyCross, Chat Card, Lark Chat |

## Quick start

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# Jalankan unit test
.\.venv\Scripts\python.exe -m pytest tests\ -q

# Jalankan semua notebook demo (data sintetis, offline)
.\.venv\Scripts\python.exe tests\run_notebooks.py
```

Semua notebook jalan dalam **mode demo** dengan data sintetis dari `shared/python/synthetic.py`. Tidak butuh database, cookies, atau data klien.

## Struktur repository

```text
maleo-data-analytics/
├── docs/            Dokumentasi lintas project (overview, arsitektur, metrik, QA, konvensi)
├── projects/        6 project kapabilitas (README + demo masing-masing)
├── shared/          Helper Python, konvensi SQL, catatan Apps Script & spreadsheet
├── examples/        Contoh input anonim dan output demo (.xlsx)
└── tests/           Unit test + runner notebook
```

## Dokumentasi

- [01 — Portfolio Overview](docs/01-overview.md)
- [02 — Data Sources](docs/02-data-sources.md)
- [03 — Metric Definitions](docs/03-metric-definitions.md)
- [04 — Reporting Workflow](docs/04-reporting-workflow.md)
- [05 — Quality Control](docs/05-quality-control.md)
- [06 — Folder & Naming Conventions](docs/06-foldering-naming.md)
- [07 — Arsitektur Sistem](docs/07-system-architecture.id.md)

## Keamanan data

Repository ini **tidak berisi data klien, credential, cookies, atau handle asli**.

- Credential ClickHouse disimpan di Apps Script Script Properties atau env var lokal.
- File cookies/sesi disimpan lokal dan di-gitignore.
- Data contoh memakai brand fiktif (`Brand A`, `Competitor 1`) dan angka sintetis.
- Export asli masuk ke `outputs/` atau `raw_data/`, keduanya di-gitignore.
- Diagram arsitektur adalah referensi generik yang didesain independen. Tidak mengekspos nama klien, endpoint internal, skema produksi, atau metrik performa asli. Screenshot presentasi internal asli tidak dipublikasikan di sini.

## Konvensi metrik

| Metrik | Formula |
|---|---|
| Engagement (IG privat) | `like_count + comments_count + unique_saves + reel_shares` |
| Engagement (TikTok publik) | `digg + share + comment` |
| ER by followers | `engagement_total / follower_count` |
| ER by views | `engagement_total / views` |
| KPI baseline / target / stretch | median / P75 / P90 |
| CPV / CPE | `cost / views`, `cost / engagement_total` |

Timezone: `Asia/Jakarta`. Tanggal akhir bersifat eksklusif. Definisi lengkap: [docs/03-metric-definitions.md](docs/03-metric-definitions.md).

## Lisensi

MIT — lihat [LICENSE](LICENSE).
