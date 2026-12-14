-- 03. IG Monthly Follower Growth — multi account
-- Placeholders: {{START_DATE}}, {{END_EXCLUSIVE}}, {{IG_USERNAMES}}
-- Example: Jan–Jul 2025 -> START_DATE='2025-01-01', END_EXCLUSIVE='2025-08-01'
WITH
    toDate('{{START_DATE}}') AS start_date,
    toDate('{{END_EXCLUSIVE}}') AS end_exclusive,
    dateDiff('month', start_date, end_exclusive) AS month_count,
    [{{IG_USERNAMES}}] AS usernames

SELECT
    u.username,
    m.month_start,
    me.followers_start,
    me.followers_end,
    me.followers_end - me.followers_start AS growth_abs,
    if(
        me.followers_start = 0 OR me.followers_start IS NULL,
        NULL,
        round((me.followers_end - me.followers_start) / me.followers_start * 100, 2)
    ) AS growth_pct
FROM
(
    SELECT arrayJoin(usernames) AS username
) AS u
CROSS JOIN
(
    SELECT arrayJoin(
        arrayMap(i -> toStartOfMonth(addMonths(start_date, i)), range(month_count))
    ) AS month_start
) AS m
LEFT JOIN
(
    SELECT
        username,
        toStartOfMonth(toDate(date)) AS month_start,
        argMin(followers, toDate(date)) AS followers_start,
        argMax(followers, toDate(date)) AS followers_end
    FROM ig_followers
    WHERE username IN usernames
      AND toDate(date) >= start_date
      AND toDate(date) < end_exclusive
    GROUP BY username, month_start
) AS me
ON me.username = u.username
AND me.month_start = m.month_start
ORDER BY m.month_start, u.username;
