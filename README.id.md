# Maleo Data Analytics Portfolio

Portfolio data analytics social media & social commerce end-to-end: scraping, social listening, otomasi database ke spreadsheet, benchmark kompetitor, reporting, analisis KOL, dan layer analytics lanjutan dengan warehouse DuckDB lokal, KPI framework, creative intelligence, funnel analytics, dashboard, dan otomasi AI insight.

> [English](README.md) | **Bahasa Indonesia**

---

## Arsitektur sistem

Referensi konseptual end-to-end ada di [`docs/architecture/conceptual-architecture.md`](docs/architecture/conceptual-architecture.md). Komponen aktual yang sudah diimplementasikan dan diverifikasi di repository ini ditampilkan di [`docs/architecture/implementation-architecture.md`](docs/architecture/implementation-architecture.md).

![Arsitektur sistem](docs/assets/system-architecture.svg)

Ringkasan sistem lama: [`docs/07-system-architecture.id.md`](docs/07-system-architecture.id.md).

![Arsitektur implementasi](docs/architecture/assets/implementation-architecture.png)

**Ringkasan arsitektur**

| Layer | Implemented / didemonstrasikan | Conceptual / usulan |
|---|---|---|
| Sumber data | Platform sosial, metadata konten, atribut kreatif, generator sintetis | API aggregator, API kompetitor, DB e-commerce |
| Ingestion | Python, batch CSV/JSON, pipeline lokal | Konektor spreadsheet, template scraping |
| Orkestrasi | `pipelines/run_pipeline.py`, GitHub Actions CI | Prefect, Airflow/Airbyte, n8n |
| Data warehouse | DuckDB medallion (bronze/silver/gold) | ClickHouse Cloud (DDL disediakan) |
| Transformasi | SQL + Python, KPI framework, ratio-of-sums | — |
| Data quality | 13 cek otomatis + laporan DQ | Alert freshness |
| Konsumsi | Dashboard Streamlit, notebook, ekspor Excel/Sheets | Tableau, Looker, Lark Dashboard |
| AI & otomasi | Insight harian rule-based, skema JSON, template n8n | Hook LLM, delivery chat |

---

## Yang ditunjukkan repository ini

```text
Sumber data (platform sintetis, metadata konten, atribut kreatif, katalog produk)
  → Generasi sintetis (brand, platform, kreator, produk, campaign fiktif)
  → Pipeline lokal (generate → load → validate → analyze → insight)
  → Warehouse DuckDB medallion (bronze/silver/gold)
  → Cek data quality (13 invarian)
  → KPI framework (ratio-of-sums, safe division)
  → Analisis e-commerce (GMV, revenue, CTR, GPM, refund, AOV, komisi)
  → Creative intelligence (pillar, template, tonalitas, durasi, korelasi)
  → Funnel analytics (views → impressions → clicks → orders, proxy agregat)
  → Dashboard Streamlit (5 halaman)
  → Insight KPI harian rule-based + opsional LLM rewrite
```

## Project

| # | Project | Yang ditunjukkan | Demo runnable |
|---|---|---|---|
| 01 | [Database → Spreadsheet Automation](projects/01-database-to-spreadsheet-automation/) | Apps Script + ClickHouse HTTP API, trigger harian | Template SQL + Apps Script |
| 02 | [Social Media Scraping](projects/02-social-media-scraping/) | Scraper TikTok/IG/YouTube/X, skema standar, dedupe, summary | 3 notebook |
| 03 | [Social Listening](projects/03-social-listening/) | Desain query, buang noise, topik & sentimen | 1 notebook |
| 04 | [Competitor Benchmarking](projects/04-competitor-benchmarking/) | SQL follower growth & benchmark konten | 1 notebook |
| 05 | [Social Media Reporting](projects/05-social-media-reporting/) | Formatter Metricool, kalkulator KPI, workbook 4 layer | 3 notebook |
| 06 | [KOL Campaign Analysis](projects/06-kol-campaign-analysis/) | Metrik KOL berbasis link: ER, CPV, CPE, breakdown phase/tier | 1 notebook |
| 07 | [E-commerce & Social Commerce Analytics](projects/07-ecommerce-performance-analytics/) | GMV, revenue, CTR, GPM, refund, AOV per produk/brand | Notebook + script analisis |
| 08 | [Creative & Content Intelligence](projects/08-creative-content-intelligence/) | Asosiasi pillar/template/tonalitas/durasi dengan performa | Notebook + script analisis |
| 09 | [Marketing Funnel & Conversion Analytics](projects/09-marketing-funnel-analytics/) | Funnel proxy agregat, konversi per stage, segmen median | Notebook + script analisis |

## Stack teknologi

| Kapabilitas | Implemented / didemonstrasikan | Conceptual / usulan |
|---|---|---|
| Orkestrasi | `pipelines/run_pipeline.py`, GitHub Actions CI | Prefect, Airflow, Airbyte, n8n |
| Data warehouse | Warehouse lokal DuckDB medallion | ClickHouse Cloud (referensi DDL) |
| Ekstraksi | Scraper Python, template SQL, Apps Script HTTP client | API publik & kompetitor |
| Pemrosesan | Python (pandas, numpy, duckdb), SQL (dialek DuckDB/ClickHouse) | — |
| Reporting | Google Sheets, Excel (openpyxl), formatter Metricool, Streamlit | Tableau, Looker, Lark Dashboard |
| Business intelligence | Dashboard Streamlit (5 halaman) + notebook analitik | Tableau, Looker, view khusus brand |
| AI / otomasi workflow | Insight KPI harian rule-based, skema JSON, template n8n, hook LLM opsional | Insight LLM, delivery chat Lark/AnyCross |

## Quick start

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# Jalankan semua test
.\.venv\Scripts\python.exe -m pytest tests\ -q

# Validasi docs, link, render mermaid
.\.venv\Scripts\python.exe tests\validate_docs.py

# Jalankan pipeline analytics penuh pada data sintetis
.\.venv\Scripts\python.exe pipelines\run_pipeline.py --scale small

# Jalankan dashboard
.\.venv\Scripts\python.exe -m streamlit run dashboards\app.py

# Eksekusi semua notebook demo (data sintetis, offline)
.\.venv\Scripts\python.exe tests\run_notebooks.py
```

Semua notebook berjalan dalam **demo mode** dengan data sintetis dari `src/synthetic/generator.py`. Tidak butuh database, cookie, atau data klien.

## Struktur repository

```text
maleo-data-analytics/
├── .github/workflows/      # CI (lint, pytest, validasi docs, secret scan, smoke pipeline, notebook)
├── automation/             # AI daily insights: prompt, skema, template n8n, generator rule-based
├── dashboards/             # Aplikasi Streamlit + screenshot hasil render
├── data/synthetic/small/   # Dataset sintetis kecil (10 tabel, di-commit untuk demo)
├── docs/                   # Dokumentasi + arsitektur + audit + data model + metrik
│   ├── architecture/       # Arsitektur konseptual & implementasi
│   ├── audit/              # Asesmen kapabilitas, matriks metrik, catatan spreadsheet referensi
│   ├── benchmarks/         # Hasil timing pipeline
│   ├── data-model/         # Star schema / medallion
│   └── metrics/            # KPI framework
├── pipelines/              # Runner pipeline end-to-end
├── projects/               # 9 project kapabilitas (07-09 baru)
├── shared/                 # Helper Python lama, konvensi SQL, catatan Apps Script & spreadsheet
├── sql/ddl/                # Referensi DDL ClickHouse
├── src/                    # Generator sintetis, KPI, warehouse, transformasi, validasi
├── tests/                  # Unit test + runner notebook + validator docs
├── .env.example            # Template konfig lokal (tanpa secret)
├── docker-compose.yml      # Referensi ClickHouse lokal opsional (tidak wajib untuk demo)
├── Makefile                # install / test / docs / pipeline / dashboard / lint
└── requirements.txt
```

## Dokumentasi

- [01 — Portfolio Overview](docs/01-overview.md)
- [02 — Data Sources](docs/02-data-sources.md)
- [03 — Metric Definitions](docs/03-metric-definitions.md)
- [04 — Reporting Workflow](docs/04-reporting-workflow.md)
- [05 — Quality Control](docs/05-quality-control.md)
- [06 — Folder & Naming Conventions](docs/06-foldering-naming.md)
- [07 — System Architecture](docs/07-system-architecture.md)
- [Arsitektur — Referensi Konseptual](docs/architecture/conceptual-architecture.md)
- [Arsitektur — Implementasi](docs/architecture/implementation-architecture.md)
- [Audit — Asesmen Kapabilitas Repository](docs/audit/repository-capability-assessment.md)
- [Audit — Matriks Cakupan Metrik](docs/audit/metric-coverage-matrix.md)
- [Audit — Asesmen Spreadsheet Referensi](docs/audit/reference-spreadsheet-assessment.md)
- [Data Model — Star Schema & Medallion](docs/data-model/star-schema.md)
- [Metrik — KPI Framework](docs/metrics/kpi-framework.md)
- [Dashboard](dashboards/README.md)
- [Insight Otomatis](automation/README.md)

## Keamanan data

Repository ini **tidak berisi data klien, kredensial, cookie, atau handle asli**.

- Kredensial ClickHouse tetap di Apps Script Script Properties atau `.env` lokal (gitignored).
- File cookie/session lokal dan gitignored.
- Data sampel menggunakan brand, platform, kreator, produk fiktif dan angka sintetis.
- Ekspor asli ke `outputs/` atau `raw_data/`, keduanya gitignored.
- Diagram arsitektur adalah referensi generik yang dirancang independen. Tidak mengekspos nama klien, endpoint internal, skema produksi, atau metrik performa asli. Screenshot presentasi internal dan spreadsheet referensi tidak dipublikasikan di sini.

## Konvensi metrik

| Metrik | Formula |
|---|---|
| Engagement | `likes + comments + shares + saves` |
| ER | `engagement_total / views` (ratio of sums) |
| CTR | `product_clicks / product_impressions` |
| GPM | `gmv / views * 1000` |
| Click-to-order rate | `orders / product_clicks` |
| Refund rate | `refunds / gmv` |
| ROAS / CPA / CPC / CPM | hanya pada ad spend sintetis |

Definisi lengkap: [docs/metrics/kpi-framework.md](docs/metrics/kpi-framework.md).

## Lisensi

MIT — lihat [LICENSE](LICENSE).
