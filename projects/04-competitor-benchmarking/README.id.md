# 04 — Competitor Benchmarking

Template SQL dan demo runnable untuk benchmark brand vs kompetitor di Instagram dan TikTok: follower growth, volume konten, views, engagement, dan delta periode vs baseline.

## File

| Path | Fungsi |
|---|---|
| `sql/ig_follower_growth.sql` | Follower growth IG, periode bebas |
| `sql/tt_follower_growth.sql` | Follower growth TikTok, periode bebas |
| `sql/ig_monthly_follower_growth.sql` | Growth bulanan IG, multi-akun |
| `sql/tt_monthly_follower_growth.sql` | Growth bulanan TikTok, multi-akun |
| `sql/ig_content_summary.sql` | Summary konten publik IG |
| `sql/ig_private_content_summary.sql` | Summary konten privat IG, snapshot terbaru |
| `sql/tt_content_summary.sql` | Summary konten publik TikTok |
| `sql/ig_period_vs_baseline.sql` | Delta periode sekarang vs baseline |
| `notebooks/01_demo_competitor_benchmark.ipynb` | Demo runnable: data sintetis → benchmark → Excel |

## Cara pakai

1. Buka file SQL, ganti `{{PLACEHOLDER}}` dengan periode dan handle.
2. Jalankan di TablePlus / ClickHouse client, export ke CSV/Excel.
3. Atau jalankan notebook demo untuk melihat bentuk summary tanpa database.

## Aturan

- `tt_channel_public` memakai `unique_id`; `tt_content_public` memakai `username`.
- Tabel privat butuh `timestamp = (SELECT MAX(timestamp) ...)` untuk snapshot terbaru.
- Pakai `argMin`/`argMax` untuk follower growth.
- Jangan campur `video_views` publik IG dengan `media_reach` privat IG.
- Engagement: IG privat = `like_count + comments_count + unique_saves + reel_shares`; TikTok publik = `digg + share + comment`.

## Catatan

- Handle di file SQL sudah anonim (`brand_a_id`, `competitor_1_id`). Ganti di lokal.
- Jangan simpan daftar handle klien asli di git.
