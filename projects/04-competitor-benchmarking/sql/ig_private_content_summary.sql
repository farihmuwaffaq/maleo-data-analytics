-- 06. IG Private Content Performance Summary — latest timestamp
-- Placeholders: {{START_DATE}}, {{END_DATE}}, {{IG_USERNAMES}}
WITH
    (SELECT max(timestamp)
     FROM ig_content_private
     WHERE username IN ({{IG_USERNAMES}})
       AND toDate(date) BETWEEN toDate('{{START_DATE}}') AND toDate('{{END_DATE}}')
    ) AS latest_ts

SELECT
    username,
    count() AS total_content,
    sum(ifNull(video_views, 0)) AS total_views,
    avg(ifNull(video_views, 0)) AS avg_views,
    sum(ifNull(media_reach, 0)) AS total_reach,
    avg(ifNull(media_reach, 0)) AS avg_reach,
    sum(
        ifNull(like_count, 0)
      + ifNull(comments_count, 0)
      + ifNull(reel_shares, 0)
      + ifNull(unique_saves, 0)
    ) AS total_engagement,
    avg(
        ifNull(like_count, 0)
      + ifNull(comments_count, 0)
      + ifNull(reel_shares, 0)
      + ifNull(unique_saves, 0)
    ) AS avg_engagement
FROM ig_content_private
WHERE toDate(date) BETWEEN toDate('{{START_DATE}}') AND toDate('{{END_DATE}}')
  AND username IN ({{IG_USERNAMES}})
  AND timestamp = latest_ts
GROUP BY username
ORDER BY username;
