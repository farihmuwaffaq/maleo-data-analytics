-- 08. IG Current Period vs Baseline Performance
-- Placeholders: {{USERNAME}}, {{CURRENT_START}}, {{CURRENT_END}}, {{BASELINE_START}}, {{BASELINE_END}}
-- Note: ig_content_private engagement = likes + comments + saves + shares.
WITH
    (SELECT max(timestamp)
     FROM ig_content_private
     WHERE username = '{{USERNAME}}'
    ) AS latest_ts,

base AS (
    SELECT
        multiIf(
            toDate(date) BETWEEN toDate('{{CURRENT_START}}') AND toDate('{{CURRENT_END}}'), 'current_period',
            toDate(date) BETWEEN toDate('{{BASELINE_START}}') AND toDate('{{BASELINE_END}}'), 'baseline_period',
            'other'
        ) AS period,
        ifNull(media_reach, 0) AS reach,
        ifNull(like_count, 0) + ifNull(comments_count, 0) + ifNull(unique_saves, 0) + ifNull(reel_shares, 0) AS engagement
    FROM ig_content_private
    WHERE username = '{{USERNAME}}'
      AND timestamp = latest_ts
      AND (
          toDate(date) BETWEEN toDate('{{CURRENT_START}}') AND toDate('{{CURRENT_END}}')
          OR toDate(date) BETWEEN toDate('{{BASELINE_START}}') AND toDate('{{BASELINE_END}}')
      )
),
agg AS (
    SELECT
        period,
        count() AS posts,
        sum(reach) AS reach_total,
        avg(reach) AS reach_avg_per_post,
        sum(engagement) AS engagement_total,
        avg(engagement) AS engagement_avg_per_post
    FROM base
    WHERE period != 'other'
    GROUP BY period
),
current AS (SELECT * FROM agg WHERE period = 'current_period'),
baseline AS (SELECT * FROM agg WHERE period = 'baseline_period')

SELECT
    current.posts AS current_posts,
    baseline.posts AS baseline_posts,
    current.reach_total AS current_reach_total,
    baseline.reach_total AS baseline_reach_total,
    if(baseline.reach_total = 0, NULL, round((current.reach_total - baseline.reach_total) / baseline.reach_total * 100, 2)) AS reach_total_delta_pct,
    round(current.reach_avg_per_post, 2) AS current_reach_avg_per_post,
    round(baseline.reach_avg_per_post, 2) AS baseline_reach_avg_per_post,
    if(baseline.reach_avg_per_post = 0, NULL, round((current.reach_avg_per_post - baseline.reach_avg_per_post) / baseline.reach_avg_per_post * 100, 2)) AS reach_avg_delta_pct,
    current.engagement_total AS current_engagement_total,
    baseline.engagement_total AS baseline_engagement_total,
    if(baseline.engagement_total = 0, NULL, round((current.engagement_total - baseline.engagement_total) / baseline.engagement_total * 100, 2)) AS engagement_total_delta_pct,
    round(current.engagement_avg_per_post, 2) AS current_engagement_avg_per_post,
    round(baseline.engagement_avg_per_post, 2) AS baseline_engagement_avg_per_post,
    if(baseline.engagement_avg_per_post = 0, NULL, round((current_engagement_avg_per_post - baseline.engagement_avg_per_post) / baseline.engagement_avg_per_post * 100, 2)) AS engagement_avg_delta_pct
FROM current
CROSS JOIN baseline;
