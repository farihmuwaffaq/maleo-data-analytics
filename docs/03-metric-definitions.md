# 03 — Metric Definitions

Consistent metric definitions used across SQL, Python, and spreadsheets.

## Core metrics

| Metric | Definition | Notes |
|---|---|---|
| Reach | Unique accounts exposed to content | TikTok: use views if reach unavailable |
| Impressions | Total exposures | One account can create multiple impressions |
| Views | Video play count | TikTok primary awareness metric |
| Engagement | Total interactions | Platform-specific formula below |
| Engagement Rate (ER) | Engagement / denominator | Always state denominator (reach, views, followers) |
| Follower Growth | End followers − start followers | Growth % = growth_abs / followers_start |
| Submission | Number of entries in an activity | Differentiate from unique participants |
| Participant | Unique accounts joining an activity | Deduplicate by account |
| ROAS | Revenue or GMV / spend | Conversion/lower funnel |

## Engagement formulas by platform

| Platform | Engagement |
|---|---|
| Instagram (private) | `like_count + comments_count + unique_saves + reel_shares` |
| Instagram (public) | `likes_count + comments_count` (saves/shares not public) |
| TikTok (public) | `digg + share + comment` |
| TikTok (private) | likes + comments + shares (per available columns) |
| X/Twitter | like + retweet + reply + quote |
| Facebook | reactions + comments + shares |

## ER formulas

```text
er_by_followers = engagement_total / follower_count
er_by_views     = engagement_total / views
ER (spreadsheet) = total_engagement / total_reach
```

## KPI framework

| KPI | Basis |
|---|---|
| Baseline | Median / P50 |
| Target | P75 |
| Stretch | P90 |
| Projected KPI | total post × KPI per post |

Median is preferred as baseline because social performance is outlier-heavy.

## KOL metrics

| Metric | Formula |
|---|---|
| CPV | cost / views |
| CPE | cost / engagement_total |
| Tier | Nano <10K, Micro 10K–99K, Macro 100K–999K, Mega ≥1M |

## Paid vs organic

- Keep paid and organic metrics separate before computing totals.
- Total reach = paid reach + organic reach.
- Total engagement = paid engagement + organic engagement.
- Document the definition whenever paid data is included.
