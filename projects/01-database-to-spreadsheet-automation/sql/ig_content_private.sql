-- IG content private — latest snapshot only.
-- Placeholders: {{START_DATE}}, {{END_DATE}}, {{IG_USERNAME}}
SELECT *
FROM ig_content_private
WHERE toDate(date) BETWEEN '{{START_DATE}}' AND '{{END_DATE}}'
  AND username = '{{IG_USERNAME}}'
  AND timestamp = (
      SELECT MAX(timestamp)
      FROM ig_content_private
      WHERE username = '{{IG_USERNAME}}'
  )
ORDER BY date ASC;
