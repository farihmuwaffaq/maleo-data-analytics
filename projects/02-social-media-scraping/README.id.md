# 02 — Social Media Scraping

Scraper dan flattener reusable untuk data publik TikTok, Instagram, YouTube, dan X/Twitter.

## Isi

| File | Fungsi |
|---|---|
| `src/tiktok_scraper.py` | Flattener metadata TikTok, filter tanggal, dedupe, summary |
| `src/youtube_scraper.py` | Video YouTube + snapshot subscriber (yt-dlp) |
| `src/instagram_scraper.py` | Konten publik + snapshot follower Instagram (instaloader) |
| `src/x_scraper.py` | Post X/Twitter (snscrape, opsional) |
| `src/classifier.py` | Klasifikasi campaign/pillar berbasis rule |
| `notebooks/01_demo_social_scraping.ipynb` | Demo runnable: data sintetis → summary → Excel |
| `notebooks/02_demo_tiktok_kol_enrichment.ipynb` | Demo runnable: enrichment follower + tiering |
| `notebooks/03_demo_youtube_scraper.ipynb` | Demo runnable: bentuk output mirip YouTube |
| `output_schema.md` | Kolom output standar dan aturan |

## Urutan cell notebook standar

1. Instalasi
2. Import
3. Konfigurasi (periode, akun, folder output, cookies, limit)
4. Helper
5. Fungsi scraper
6. Jalankan scraping
7. Bersihkan dan validasi
8. Tabel summary
9. Export
10. Patch/update

## Demo vs live

- **Demo** (default): notebook jalan dengan data sintetis, tanpa jaringan, tanpa cookies. Aman untuk CI dan reviewer.
- **Live**: install dependensi opsional (`yt-dlp`, `instaloader`, `requests`), simpan cookies di file lokal yang di-gitignore, jalankan lokal. Jangan commit cookies atau token.

## Aturan utama

- Timezone: `Asia/Jakarta`. `END_LOCAL` bersifat eksklusif.
- Dedupe berdasarkan `(account_username, content_id, content_url)`.
- Simpan `scrape_log` dan `failed_urls`; retry sebelum dikeluarkan.
- Follower count boleh di-patch manual, lalu hitung ulang ER.
- `er_by_followers = engagement_total / follower_count`; `er_by_views = engagement_total / views`.
