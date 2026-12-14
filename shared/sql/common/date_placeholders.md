# SQL conventions — Maleo social media reporting

Placeholders used in every template. Replace before running.

| Placeholder | Meaning | Example |
|---|---|---|
| `{{START_DATE}}` | Inclusive start date | `2026-01-01` |
| `{{END_DATE}}` | Inclusive end date | `2026-01-31` |
| `{{END_EXCLUSIVE}}` | Exclusive end boundary (use for monthly/yearly ranges) | `2026-02-01` |
| `{{IG_USERNAMES}}` | List of IG handles | `'brand_a_id','competitor_1_id'` |
| `{{TT_USERNAMES}}` | List of TikTok handles | `'brand_a.id','competitor_1.id'` |
| `{{USERNAME}}` | Single handle | `'brand_a_id'` |
| `{{YEARS}}` | List of years | `2024,2025,2026` |

## Table map

| Table | Platform | Purpose | Key columns |
|---|---|---|---|
| `ig_followers` | Instagram | Daily follower snapshots | `date, username, followers` |
| `tt_channel_public` | TikTok | Public channel snapshots | `date, unique_id, nickname, followers, followers_growth` |
| `tt_channel_private` | TikTok | Private channel snapshots | `date, username, followers, followers_growth` |
| `ig_content_public` | Instagram | Public content | `post_time, username, video_views, likes_count, comments_count` |
| `ig_content_private` | Instagram | Private content | `date, username, media_reach, video_views, like_count, comments_count, reel_shares, unique_saves, timestamp` |
| `tt_content_public` | TikTok | Public content | `date_created, username, play, digg, share, comment` |
| `tt_content_private` | TikTok | Private content | `date_posted, username, timestamp, ...` |
| `x_followers` | X | Daily follower snapshots | `date, username, followers, followers_growth` |
| `x_content_private` | X | Private content | `time, username, ...` |
| `yt_channel_private` | YouTube | Private channel | `date, username, ...` |

## Rules

- Use `argMin`/`argMax` for follower growth; data is not guaranteed daily.
- For `tt_channel_public`, the handle column is `unique_id`, not `username`.
- Private tables have multiple crawl snapshots. Filter `timestamp = max(timestamp)` unless validating a specific snapshot.
- Use `END_EXCLUSIVE` for monthly ranges to avoid double counting.
- Never mix IG public `video_views` with IG private `media_reach` — they are different metrics.
- IG private engagement = `like_count + comments_count + unique_saves + reel_shares`.
- TikTok public engagement = `digg + share + comment`.
- Avoid `SELECT *` for dashboards; use it only for raw exports and audits.
- After running, check accounts that returned no rows: wrong handle, missing dates, or not yet crawled.
