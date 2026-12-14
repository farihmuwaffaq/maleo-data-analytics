-- 05. IG Public Content Performance Summary
-- Placeholders: {{START_DATE}}, {{END_DATE}}, {{IG_USERNAMES}}
SELECT
    username,
    count() AS total_content,
    sum(ifNull(video_views, 0)) AS total_views,
    avgIf(video_views, video_views IS NOT NULL) AS avg_views,
    sum(ifNull(likes_count, 0) + ifNull(comments_count, 0)) AS total_engagement,
    avg(ifNull(likes_count, 0) + ifNull(comments_count, 0)) AS avg_engagement
FROM ig_content_public
WHERE toDate(post_time) BETWEEN toDate('{{START_DATE}}') AND toDate('{{END_DATE}}')
  AND username IN ({{IG_USERNAMES}})
GROUP BY username
ORDER BY username;
