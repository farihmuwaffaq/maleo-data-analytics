-- TikTok daily followers (public channel table, key = unique_id).
-- Placeholders: {{START_DATE}}, {{END_DATE}}, {{TT_USERNAME}}
SELECT *
FROM tt_channel_public
WHERE date BETWEEN '{{START_DATE}}' AND '{{END_DATE}}'
  AND unique_id = '{{TT_USERNAME}}'
ORDER BY date ASC;
