# 07 — Arsitektur Sistem

Referensi konseptual end-to-end tentang bagaimana sumber data, data warehouse, analitik, business intelligence, otomasi reporting, dan insight berbasis AI saling berhubungan.

![Arsitektur sistem](assets/system-architecture.svg)

- Fallback PNG: [`assets/system-architecture.png`](assets/system-architecture.png)
- Sumber yang bisa diedit: [`assets/system-architecture.mmd`](assets/system-architecture.mmd)

> **Legend status yang dipakai di dokumen ini**
>
> | Label | Artinya |
> |---|---|
> | **Implemented** | Kode, SQL, atau Apps Script yang ada dan berjalan di repository ini, diuji lewat demo atau unit test |
> | **Demonstrated** | Notebook runnable dengan data sintetis, tanpa credential asli |
> | **Template** | Query/script/pattern yang perlu dikonfigurasi lokal dengan credential asli |
> | **Conceptual** | Komponen usulan atau alternatif untuk konteks arsitektur; belum dibangun di sini |
>
> Arsitektur ini adalah referensi generik yang didesain independen. Tidak berisi nama klien, credential, endpoint internal, skema produksi, atau data performa asli. Screenshot presentasi internal asli tidak dipublikasikan di repository ini.

---

## 1. Ikhtisar arsitektur

Tiga layer, terhubung dari kiri ke kanan:

```text
Sumber Data ──▶ Data Warehouse ──▶ Konsumsi Data
(performa +     (ClickHouse Cloud:   (reporting operasional,
 kategorikal)     ingest → simpan →   BI, otomasi reporting,
                  proses → sajikan)   AI & otomasi workflow)
```

| Layer | Tujuan | Jangkar repository |
|---|---|---|
| Sumber Data | Metrik performa platform plus label konten kategorikal | `shared/python/synthetic.py`, `examples/sample-inputs/`, scraper di project 02 |
| Data Warehouse | Penyimpanan pusat dan layer pemrosesan SQL (ClickHouse Cloud) | `projects/01-.../sql/`, `projects/04-.../sql/`, ingestion HTTP via Apps Script |
| Konsumsi Data | Output siap report, spreadsheet, dashboard, pengiriman insight | notebook project 05 dan 06, `shared/python/excel_exporter.py`, tulisan Apps Script |

Repository ini adalah portofolio **potongan kapabilitas** dari arsitektur tersebut. Tidak semua komponen diimplementasikan end-to-end; setiap potongan diberi label di bawah.

## 2. Masalah bisnis dan tujuan

**Masalah.** Tim reporting media sosial mengambil angka dari beberapa platform, menyimpan label konten di spreadsheet atau tracker, dan membangun ulang tabel report yang sama setiap periode. Export manual lambat, rawan salah, dan bisa menimpa label yang dikelola analis.

**Tujuan.**

1. Satu jalur berulang dari data platform ke tabel siap report.
2. Definisi metrik konsisten di SQL, Python, dan spreadsheet (lihat `docs/03-metric-definitions.md`).
3. Otomasi aman yang menjaga label manual dan tidak pernah menyimpan credential di git.
4. Demo yang bisa direview: setiap kapabilitas non-trivial jalan offline dengan data sintetis.
5. Arsitektur yang bisa diperluas: batas jelas tempat orkestrasi, tools BI, dan workflow AI bisa menempel nanti.

## 3. Sumber data

| Sumber | Kategori | Status | Bukti di repository |
|---|---|---|---|
| Export Metricool (X/Twitter, Facebook, Instagram, TikTok, YouTube) | Performa | **Demonstrated** (formatter CSV) | `projects/05-social-media-reporting/src/metricool_formatter.py`, notebook 01 |
| Instagram, TikTok, YouTube, X | Performa | **Template** (scraper) + **Demonstrated** (demo sintetis) | `projects/02-social-media-scraping/src/*.py`, `output_schema.md` |
| API publik & kompetitor | Performa | **Conceptual** | Belum diimplementasikan; scraper platform publik adalah analog terdekat yang ada |
| Lark Base | Kategorikal | **Conceptual** | Hanya disebut sebagai permukaan konsumsi; tidak ada kode integrasi Lark |
| Metadata konten | Kategorikal | **Demonstrated** (kolom sheet pada data sintetis) | `projects/05-social-media-reporting/spreadsheet/raw_working_summary_structure.md` |
| Pelabelan konten | Kategorikal | **Demonstrated** (classifier berbasis aturan) + label sheet manual | `projects/02-social-media-scraping/src/classifier.py`, langkah 5 `docs/04-reporting-workflow.md` |
| List link KOL | Input kategorikal | **Demonstrated** | `projects/06-kol-campaign-analysis/input_template/kol_links_template.csv` |
| Export social listening | Input kategorikal | **Demonstrated** (hanya mention sintetis) | `projects/03-social-listening/` |

## 4. Ingesti data

- **ClickHouse HTTP API** (`FORMAT JSON`) — **Template / skrip Implemented**. `projects/01-database-to-spreadsheet-automation/apps-script/Code.gs` membaca credential dari Script Properties dan menjalankan job terparameter.
- **Job runner Apps Script dengan `LockService`** — **Skrip Implemented**. Satu fungsi utama (`daily_update_all_social`) menjalankan semua job; ada helper untuk membuat trigger harian.
- **Klien Python** (`clickhouse_client.py`) — **Template** untuk pengujian lokal dan paritas notebook dengan alur Apps Script.
- **Template scraper** — **Template**. Scraper platform butuh cookie/sesi lokal (di-gitignore); notebook demo tidak pernah menyentuh jaringan.
- **Batch CSV / list link** — **Demonstrated** lewat formatter Metricool dan template link KOL.

Ingesti menulis ke tab Google Sheets khusus (`update_own_ig_db`, `update_own_tiktok_db`, ...) dan hanya mengosongkan rentang kolom DB sehingga kolom manual di sebelah kanan tetap aman saat refresh.

## 5. Data warehouse

**ClickHouse Cloud** adalah warehouse referensi. Di repository ini warehouse diwakili oleh template SQL dan klien lokal; tidak ada instance database yang dibundel.

| Kepentingan | Status | Catatan |
|---|---|---|
| Penyimpanan data performa | **Template** (SQL menarget tabel `ig_*`, `tt_*`, `x_*`, `yt_*`) | Grup tabel dijelaskan di `docs/02-data-sources.md`; skema produksi tidak disertakan |
| Penyimpanan data kategorikal & label | **Conceptual** di warehouse; **Demonstrated** sebagai kolom spreadsheet | Label berada di kanan kolom DB di sheet report |
| Pemrosesan berbasis SQL | **Template** | File SQL project 01 dan 04 dengan `{{PLACEHOLDERS}}` |
| Agregasi KPI harian | **Demonstrated** di Python; **Template** di SQL | `kpi_calculator.py`, notebook report summary |
| Dataset siap reporting | **Demonstrated** (output Excel) | `examples/sample-outputs/` |
| Manajemen periode reporting | **Template** | `shared/sql/common/date_placeholders.md`; `Asia/Jakarta`, tanggal akhir eksklusif |

### Alternatif orkestrasi

| Tool | Status |
|---|---|
| Trigger Apps Script berbasis waktu (~09:30 WIB) | **Skrip Implemented** (jalur produksi sesuai dokumen project 01) |
| Prefect | **Conceptual** — tidak ada kode di repo |
| Astronomer / Airflow | **Conceptual** — tidak ada kode di repo |
| Airbyte | **Conceptual** — tidak ada kode di repo |

Hanya trigger Apps Script yang ada di repository ini. Prefect, Airflow, dan Airbyte dicantumkan sebagai alternatif arsitektural untuk tim yang butuh cakupan penjadwalan dan konektor lebih luas.

## 6. Pemrosesan dan transformasi data

- **Transformasi SQL** — **Template**. Follower growth, content summary, breakdown bulanan, delta periode-vs-baseline (`projects/04-competitor-benchmarking/sql/`), plus snippet bersama (`shared/sql/snippets/`).
- **Cleaning dan enrichment** — **Demonstrated**. Normalisasi timezone ke `Asia/Jakarta`, dedupe `(account_username, content_id, content_url)`, tiering KOL (`categorize_kol_tier`), klasifikasi konten berbasis aturan.
- **Perhitungan KPI** — **Demonstrated**. Baseline median / P75 / P90 dan proyeksi di `projects/05-social-media-reporting/src/kpi_calculator.py`, tercakup unit test.
- **Pemrosesan social listening** — **Demonstrated** pada mention sintetis: pembuatan query, buang noise, summary topik dan sentimen.
- **Tabel summary report** — **Demonstrated**. Sheet summary siap deck lewat `excel_exporter.py`.

## 7. Business intelligence

| Permukaan | Status | Catatan |
|---|---|---|
| Workbook Excel | **Demonstrated** | Dihasilkan notebook demo ke `outputs/`; contoh aman di `examples/sample-outputs/` |
| Workbook report Google Sheets | **Template** | Struktur 4 layer di `projects/05-social-media-reporting/spreadsheet/raw_working_summary_structure.md` |
| Tableau | **Conceptual** | Tidak ada workbook atau koneksi di repo |
| Looker | **Conceptual** | Tidak ada LookML atau koneksi di repo |
| Reporting spesifik brand | **Conceptual** | Data contoh hanya memakai brand fiktif (`Brand A`, `Competitor 1`) |

## 8. Otomasi reporting

- **Refresh harian Google Sheets + Apps Script** — **Skrip Implemented / Template**. Trigger harian, proteksi lock, penjagaan kolom manual, menu dan helper test di `Code.gs`.
- **Formatter Metricool** — **Demonstrated**. Menormalkan export X dan Facebook menjadi tabel master.
- **Kalkulator KPI** — **Demonstrated**. Statistik distribusi dan proyeksi.
- **Checklist QA** — **Terdokumentasi**. `docs/05-quality-control.md` dan daftar QA pra-deck di project 05.
- **Penjagaan label manual** — **Aturan desain Implemented**. Label di sebelah kanan rentang kolom DB; didokumentasikan di project 01.

## 9. Insight berbasis AI

Semua item di layer ini **Conceptual / usulan**; tidak ada kode AI, n8n, AnyCross, atau Lark Chat di repository ini.

Alur yang diusulkan:

```text
Dataset siap reporting (ClickHouse / Sheets)
  → Insight KPI harian dibuat oleh AI agent / LLM
  → n8n (atau AnyCross) mengorkestrasi workflow
  → JSON payload → Chat Card → notifikasi Lark Chat
```

Maksud desain: layer AI berada di hilir layer KPI deterministik. Angka berasal dari SQL/Python yang sudah diuji; layer AI hanya meringkas dan mengirim. Implementasi di masa depan harus menyimpan credential di env var atau Script Properties dan tidak boleh mengirim data klien mentah ke model pihak ketiga tanpa persetujuan.

## 10. Pertimbangan kualitas data dan keamanan

**Kualitas data**

- Timezone `Asia/Jakarta`; tanggal akhir eksklusif; periode dan cut-off tertulis di setiap report (`docs/03-metric-definitions.md`, `docs/05-quality-control.md`).
- Dedupe pada `(account_username, content_id, content_url)`; simpan `scrape_log` dan `failed_urls`.
- Snapshot tabel privat memakai `timestamp` terbaru; jangan campur `video_views` IG publik dengan `media_reach` IG privat.
- Label manual divalidasi sebelum deck; angka summary dicek silang antar sheet, chart, dan naratif.
- Setiap demo jalan dengan data sintetis sehingga test deterministik dan offline.

**Keamanan dan kerahasiaan**

- Credential ClickHouse hanya di Script Properties Apps Script atau env var lokal.
- File cookie/sesi lokal dan di-gitignore; `.env`, `*token*`, `*cookie*`, `*credential*`, `secrets/` diabaikan.
- Export asli masuk `outputs/` atau `raw_data/`, keduanya di-gitignore.
- Tidak ada nama klien, handle asli, biaya, mention mentah, skema produksi, atau endpoint yang dipublikasikan.
- Screenshot arsitektur internal asli tidak disertakan di repository ini; diagram ini digambar ulang dari konsep generik.

**Catatan NDA / IP.** *Pola* arsitektur (sumber → warehouse → konsumsi) adalah standar industri. Label internal (Lark Base, AnyCross, Chat Card, tooling spesifik brand) adalah nama produk generik, bukan identitas klien. Publikasi tetap keputusan pemilik repository: pastikan dengan pemberi kerja/klien bahwa menyebut tool-tool ini di portofolio dapat diterima sebelum merge branch ini ke `main`. Disclaimer portofolio bukan pengganti otorisasi publikasi.

## 11. Stack teknologi

| Layer | Implemented / didemonstrasikan | Conceptual / usulan |
|---|---|---|
| Ingesti | ClickHouse HTTP API (Apps Script, Python), input batch CSV | API publik/kompetitor, Lark Base |
| Orkestrasi | Trigger Apps Script + `LockService` | Prefect, Astronomer / Airflow, Airbyte |
| Penyimpanan | ClickHouse Cloud (template SQL) | Lark Base sebagai penyimpanan kategorikal |
| Pemrosesan | SQL (dialek ClickHouse), Python (pandas, numpy) | — |
| Reporting | Google Sheets, Excel (openpyxl), formatter Metricool | Lark Base, Lark Dashboard |
| BI | Workbook summary Excel | Tableau, Looker, tampilan spesifik brand |
| Otomasi | Apps Script; workflow ala n8n hanya dijelaskan konseptual | n8n, AnyCross, Chat Card, notifikasi Lark Chat |
| AI | — | AI Agent, insight KPI harian berbasis LLM |

## 12. Pemetaan project yang ada

| Project | Layer arsitektur | Peran dalam arsitektur |
|---|---|---|
| 01 — Otomasi Database ke Spreadsheet | Ingesti → Otomasi reporting | Tarik terjadwal dari ClickHouse ke workbook report dengan penulisan aman label |
| 02 — Social Media Scraping | Sumber data → Pemrosesan | Template pengumpulan platform publik, schema standar, dedupe, classifier |
| 03 — Social Listening | Sumber data → Pemrosesan → BI | Alur analisis mention dan output demo sintetis |
| 04 — Competitor Benchmarking | Pemrosesan warehouse | Template SQL untuk follower growth, content summary, delta baseline |
| 05 — Social Media Reporting | Pemrosesan → BI | Formatter Metricool, kalkulator KPI, tabel summary report, struktur workbook |
| 06 — KOL Campaign Analysis | Pemrosesan → BI | Metrik KOL berbasis link, tiering, breakdown fase/aktivasi, report Excel |

## 13. Status implementasi

| Komponen | Status | Bukti |
|---|---|---|
| Template SQL ClickHouse (konten sendiri, follower, kompetitor) | Template | `projects/01-.../sql/`, `projects/04-.../sql/` |
| Pipeline Apps Script ClickHouse → Google Sheets | Skrip Implemented | `projects/01-.../apps-script/Code.gs` |
| Klien Python ClickHouse | Template | `projects/01-.../clickhouse_client.py` |
| Scraper platform (TikTok, IG, YouTube, X) | Template | `projects/02-.../src/` |
| Classifier konten berbasis aturan | Implemented | `projects/02-.../src/classifier.py` |
| Helper bersama, data sintetis, exporter Excel | Implemented + teruji | `shared/python/`, `tests/test_helpers.py` |
| Notebook demo (9) | Demonstrated dengan data sintetis | `projects/*/notebooks/`, `tests/run_notebooks.py` |
| Workflow social listening | Demonstrated | `projects/03-.../` |
| Summary benchmark kompetitor | Demonstrated | `projects/04-.../` |
| Formatter Metricool + kalkulator KPI + summary report | Demonstrated | `projects/05-.../` |
| Analisis campaign KOL | Demonstrated | `projects/06-.../` |
| Lark Base / Lark Dashboard | Conceptual | Tidak ada di repo |
| Tableau / Looker / reporting spesifik brand | Conceptual | Tidak ada di repo |
| Prefect / Astronomer / Airflow / Airbyte | Conceptual | Tidak ada di repo |
| Insight KPI harian, AI Agent, n8n, AnyCross, JSON payload, Chat Card, Lark Chat | Conceptual | Tidak ada di repo |

## 14. Peluang peningkatan di masa depan

1. Tambahkan layer orkestrasi (Prefect, Airflow, atau Airbyte) jika ingesti tumbuh melebihi satu trigger harian.
2. Materialisasi agregat KPI harian sebagai tabel atau view ClickHouse agar tools BI langsung query data siap reporting.
3. Tambah tabel label di sisi warehouse dengan kunci stabil untuk menggantikan kolom sheet manual.
4. Publikasikan dashboard BI (Tableau atau Looker) di atas dataset siap reporting.
5. Implementasikan layer insight AI di hilir output KPI yang sudah diuji, dengan persetujuan dan kontrol penanganan data.
6. Tambah pemeriksaan schema dan freshness pada job harian, plus alerting saat job gagal.

---

Lihat juga: [`01-overview.md`](01-overview.md), [`02-data-sources.md`](02-data-sources.md), [`04-reporting-workflow.md`](04-reporting-workflow.md).
