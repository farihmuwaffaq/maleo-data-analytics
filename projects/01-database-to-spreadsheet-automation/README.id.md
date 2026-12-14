# 01 — Otomasi Database ke Spreadsheet

Pipeline otomatis dari ClickHouse Cloud ke Google Sheets menggunakan Apps Script HTTP API + trigger harian.

## Masalah

Workbook report butuh data social media segar setiap hari. Export manual lambat, rawan error, dan menimpa kolom label manual yang diisi analyst.

## Solusi

- Apps Script membaca credential ClickHouse dari **Script Properties** (tidak pernah hardcode).
- Query dijalankan lewat ClickHouse HTTP API dengan `FORMAT JSON`.
- Hasil ditulis ke tab tujuan; hanya area kolom DB yang dibersihkan, sehingga kolom manual di kanan tetap aman.
- Satu master function (`daily_update_all_social`) menjalankan semua job dengan `LockService`, dijadwalkan harian ~09:30 WIB.

## File

| Path | Fungsi |
|---|---|
| `apps-script/Code.gs` | Script lengkap (helper, job runner, test, trigger, menu) |
| `apps-script/config.js` | Konstanta dan key property |
| `apps-script/jobs.template.js` | Template job dengan placeholder |
| `sql/*.sql` | Template query per job |

## Setup

1. Buka Google Sheet target → **Extensions → Apps Script**.
2. Paste `Code.gs` ke `Code.gs`. Simpan.
3. **Project Settings → Script Properties**, tambahkan:
   - `CH_HOST` (host saja, tanpa `https://`)
   - `CH_DB`
   - `CH_USER`
   - `CH_PASS`
   - `CH_HTTP_PORT` (`8443`, fallback `443`)
4. Jalankan `test_clickhouse_connection()` → authorize → cek tab `connection_test` berisi `ok = 1`.
5. Jalankan `test_first_job_only()` → pastikan satu sheet terisi.
6. Jalankan `daily_update_all_social()` → pastikan semua sheet terisi.
7. Jalankan `create_daily_trigger_0930_wib_all()` sekali → cek trigger di menu **Triggers**.

## Aturan aman

- Kolom manual (label, paid metrics) wajib di **kanan** kolom DB.
- Jangan commit `CH_PASS` atau credential apa pun. Simpan hanya di Script Properties.
- Satu trigger saja, mengarah ke `daily_update_all_social`.

## Troubleshooting

| Gejala | Kemungkinan penyebab | Solusi |
|---|---|---|
| `CH config belum lengkap` | Script Properties kurang | Isi semua key wajib |
| HTTP 401 | User/password salah | Cek `CH_USER`, `CH_PASS` |
| HTTP 403 | Permission atau aturan IP | Cek akses user ClickHouse |
| HTTP 404 | Host/port/db salah | Cek `CH_HOST`, `CH_DB`, `CH_HTTP_PORT` |
| Sheet kosong | Query valid, data tidak ada | Cek handle, range tanggal, timestamp |
| Kolom manual hilang | Kolom di dalam area DB | Pindahkan kolom manual ke kanan DB |
| Update dobel | Trigger ganda | Hapus trigger lama, buat ulang |
