-- 07. TikTok Public Content Performance Summary
-- Placeholders: {{START_DATE}}, {{END_DATE}}, {{TT_USERNAMES}}
-- Engagement default: digg + share + comment.
SELECT
    username,
    count() AS total_content,
    sum(ifNull(play, 0)) AS total_views,
    avg(ifNull(play, 0)) AS avg_views,
    sum(ifNull(digg, 0) + ifNull(share, 0) + ifNull(comment, 0)) AS total_engagement,
    avg(ifNull(digg, 0) + ifNull(share, 0) + ifNull(comment, 0)) AS avg_engagement
FROM tt_content_public
WHERE toDate(date_created) BETWEEN toDate('{{START_DATE}}') AND toDate('{{END_DATE}}')
  AND username IN ({{TT_USERNAMES}})
GROUP BY username
ORDER BY username;
