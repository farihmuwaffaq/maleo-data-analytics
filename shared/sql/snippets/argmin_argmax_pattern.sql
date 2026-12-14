-- Pattern: argMin/argMax follower growth for an arbitrary period.
-- Works even when snapshots are missing on some days.
SELECT
    username,
    min(toDate(date)) AS first_date,
    max(toDate(date)) AS last_date,
    argMin(followers, toDate(date)) AS followers_start,
    argMax(followers, toDate(date)) AS followers_end,
    argMax(followers, toDate(date)) - argMin(followers, toDate(date)) AS growth_abs
FROM ig_followers
WHERE username IN ('brand_a_id', 'competitor_1_id')
  AND toDate(date) BETWEEN toDate('2026-01-01') AND toDate('2026-03-31')
GROUP BY username;
