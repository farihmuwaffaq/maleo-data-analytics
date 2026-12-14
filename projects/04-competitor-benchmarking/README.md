# 04 — Competitor Benchmarking

SQL templates and a runnable demo for benchmarking brand vs competitors on Instagram and TikTok: follower growth, content volume, views, engagement, and period-vs-baseline deltas.

## Files

| Path | Purpose |
|---|---|
| `sql/ig_follower_growth.sql` | IG follower growth, free period |
| `sql/tt_follower_growth.sql` | TikTok follower growth, free period |
| `sql/ig_monthly_follower_growth.sql` | IG monthly growth, multi-account |
| `sql/tt_monthly_follower_growth.sql` | TikTok monthly growth, multi-account |
| `sql/ig_content_summary.sql` | IG public content summary |
| `sql/ig_private_content_summary.sql` | IG private content summary, latest snapshot |
| `sql/tt_content_summary.sql` | TikTok public content summary |
| `sql/ig_period_vs_baseline.sql` | Current period vs baseline deltas |
| `notebooks/01_demo_competitor_benchmark.ipynb` | Runnable demo: synthetic data → benchmark → Excel |

## Usage

1. Open the SQL file, replace `{{PLACEHOLDERS}}` with your period and handles.
2. Run in TablePlus / ClickHouse client, export to CSV/Excel.
3. Or run the demo notebook to see the expected summary shape without a database.

## Rules

- `tt_channel_public` uses `unique_id`; `tt_content_public` uses `username`.
- Private tables need `timestamp = (SELECT MAX(timestamp) ...)` to pick the latest snapshot.
- Use `argMin`/`argMax` for follower growth.
- Never mix IG public `video_views` with IG private `media_reach`.
- Engagement: IG private = `like_count + comments_count + unique_saves + reel_shares`; TikTok public = `digg + share + comment`.

## Notes

- Handles in SQL files are anonymized (`brand_a_id`, `competitor_1_id`). Replace locally.
- Keep real client handle lists out of git.
