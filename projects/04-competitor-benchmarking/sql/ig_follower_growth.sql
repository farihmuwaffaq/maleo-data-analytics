-- 01. IG Follower Growth — free period
-- Placeholders: {{START_DATE}}, {{END_DATE}}, {{IG_USERNAMES}}
-- Output: username, first_date, last_date, followers_start, followers_end, growth_abs, growth_pct
WITH
    toDate('{{START_DATE}}') AS start_date,
    toDate('{{END_DATE}}') AS end_date,
    [{{IG_USERNAMES}}] AS usernames,

filtered AS (
    SELECT
        username,
        toDate(date) AS d,
        followers
    FROM ig_followers
    WHERE username IN usernames
      AND toDate(date) BETWEEN start_date AND end_date
),
period AS (
    SELECT
        username,
        min(d) AS first_date,
        max(d) AS last_date,
        argMin(followers, d) AS followers_start,
        argMax(followers, d) AS followers_end
    FROM filtered
    GROUP BY username
)
SELECT
    username,
    first_date,
    last_date,
    followers_start,
    followers_end,
    followers_end - followers_start AS growth_abs,
    if(
        followers_start = 0 OR followers_start IS NULL,
        NULL,
        round((followers_end - followers_start) / followers_start * 100, 2)
    ) AS growth_pct
FROM period
ORDER BY growth_pct DESC NULLS LAST;
