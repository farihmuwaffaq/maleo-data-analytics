# Standard Output Schema — Social Media Scraping

Every scraper writes rows with this schema. Consistent names make downstream summaries and spreadsheets trivial.

| Column | Description |
|---|---|
| `brand` | Account owner, e.g. Brand A, Competitor 1 |
| `platform` | TikTok, Instagram, YouTube, X |
| `account_username` | Handle without @ |
| `channel_url` | Profile/channel URL |
| `content_id` | Platform-unique content id |
| `content_url` | Content URL |
| `publish_datetime` | Publish time, WIB (`Asia/Jakarta`) |
| `publish_date` | Publish date, `YYYY-MM-DD` |
| `content_type` | video / photo / reel / tweet |
| `title` / `caption` / `description` | Text fields for classification |
| `content_pillar` | Manual or rule-based label |
| `campaign_flag` | Yes / No / Need Review |
| `campaign_match_basis` / `campaign_keywords_found` | Rule-match trace |
| `views` | Views/play count when available |
| `likes`, `comments`, `shares`, `saves`, `reposts`, `quotes` | Engagement components |
| `engagement_total` | Sum used for ER |
| `follower_count` | Snapshot denominator |
| `er_by_followers` | `engagement_total / follower_count` |
| `er_by_views` | `engagement_total / views` |
| `duration_sec` | Video duration |
| `hashtags` | Comma-joined tags |
| `scrape_status` / `scrape_notes` | Success/partial/failed + error notes |

## Rules

- END date is **exclusive**: `END_LOCAL 2026-04-01` covers through 2026-03-31 23:59:59.
- Timezone is always `Asia/Jakarta`.
- Deduplicate on `(account_username, content_id, content_url)`.
- Content with unreadable dates goes to `validation_unknown_date`, never silently dropped.
- Failed URLs go to `failed_urls` with error notes; retry before excluding.
- Cookies/tokens stay local (gitignored); use placeholder paths in shared code.
