# Standard Column Map

Column naming conventions across raw exports, master tables, and reports.

## Content performance (cross-platform standard)

| Standard column | Notes |
|---|---|
| `brand` | Brand/owner name |
| `platform` | Instagram, TikTok, YouTube, X, Facebook |
| `account_username` | Handle without @ |
| `content_id` | Platform-unique id |
| `content_url` | Content URL |
| `publish_date` / `publish_datetime` | WIB timezone |
| `content_type` / `content_format` | reel, video, photo, carousel, post |
| `caption` / `content_text` | Text |
| `views` / `video_views_total` | Views/plays |
| `reach` / `reach_total` | Unique accounts |
| `impressions` / `impressions_total` | Total exposures |
| `likes`, `comments`, `shares`, `saves` | Engagement components |
| `engagement_total` | Sum for ER |
| `follower_count` | Snapshot denominator |
| `er_by_followers`, `er_by_views` | ER variants |

## Metricool formatter output

- X: `Date and Year, month, Date, content_id, Link, Caption, Like, retweet, reply, Thread, ER, Organic Reach, Organic Impressions, Paid Reach, Paid Impressions, Total Impressions, Total Reach, Total Engagement/Interactions, Profile Visits, Campaign, Type Content, Pillar, Product`
- Facebook: `published_at, content_id, content_url, thumbnail_url, content_text, impressions_total, reach_total, video_views_total, watch_time_seconds_total, avg_time_watched_seconds, likes, comments, shares, total_engagement, engagement_rate, clicks, link_clicks, spent, content_format, post_type`
