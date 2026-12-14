-- Example competitor handle groups.
-- In a public portfolio repo these use anonymized names; swap with real handles locally.
-- Keep real client handle lists out of version control.

-- Generic brand-vs-competitor group (edit handles per engagement)
-- IG:  'brand_a_id','competitor_1_id','competitor_2_id'
-- TT:  'brand_a.id','competitor_1.id','competitor_2.id'

-- Example: follower growth across a competitor set (IG)
-- WITH usernames AS (SELECT ['brand_a_id','competitor_1_id','competitor_2_id'] AS handles)
-- SELECT username, count() AS snapshots, max(followers) AS followers_latest
-- FROM ig_followers
-- WHERE username IN (SELECT arrayJoin(handles) FROM usernames)
--   AND toDate(date) >= toDate('2026-01-01')
-- GROUP BY username
-- ORDER BY followers_latest DESC;
