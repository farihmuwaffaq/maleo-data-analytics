# 02 — Social Media Scraping

Reusable scrapers and flatteners for TikTok, Instagram, YouTube, and X/Twitter public data.

## What is included

| File | Purpose |
|---|---|
| `src/tiktok_scraper.py` | TikTok metadata flattener, date filtering, dedupe, summaries |
| `src/youtube_scraper.py` | YouTube videos + channel subscriber snapshots (yt-dlp) |
| `src/instagram_scraper.py` | Instagram public content + follower snapshots (instaloader) |
| `src/x_scraper.py` | X/Twitter posts (snscrape, optional) |
| `src/classifier.py` | Rule-based campaign/pillar classification |
| `notebooks/01_demo_social_scraping.ipynb` | Runnable demo: synthetic data → summary → Excel |
| `notebooks/02_demo_tiktok_kol_enrichment.ipynb` | Runnable demo: follower enrichment + tiering |
| `notebooks/03_demo_youtube_scraper.ipynb` | Runnable demo: YouTube-like output shape |
| `output_schema.md` | Standard output columns and rules |

## Standard notebook cell order

1. Installation
2. Imports
3. Configuration (period, accounts, output dir, cookies, limits)
4. Helper functions
5. Scraper functions
6. Run scraping
7. Clean and validate
8. Summary tables
9. Export
10. Patch/update

## Demo vs live

- **Demo** (default): notebooks run on synthetic data, no network, no cookies. Safe for CI and reviewers.
- **Live**: install optional deps (`yt-dlp`, `instaloader`, `requests`), put cookies in a local gitignored file, and run locally. Never commit cookies or tokens.

## Key rules

- Timezone: `Asia/Jakarta`. `END_LOCAL` is exclusive.
- Deduplicate by `(account_username, content_id, content_url)`.
- Keep `scrape_log` and `failed_urls`; retry before excluding.
- Follower count can be patched manually, then recompute ER.
- `er_by_followers = engagement_total / follower_count`; `er_by_views = engagement_total / views`.
