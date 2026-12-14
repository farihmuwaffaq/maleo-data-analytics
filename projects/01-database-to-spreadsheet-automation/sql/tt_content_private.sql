-- TikTok content private — latest snapshot only.
-- Placeholders: {{START_DATE}}, {{END_DATE}}, {{TT_USERNAME}}
SELECT *
FROM tt_content_private
WHERE toDate(date_posted) BETWEEN '{{START_DATE}}' AND '{{END_DATE}}'
  AND username = '{{TT_USERNAME}}'
  AND timestamp = (
      SELECT MAX(timestamp)
      FROM tt_content_private
      WHERE username = '{{TT_USERNAME}}'
  )
ORDER BY date_posted ASC;
