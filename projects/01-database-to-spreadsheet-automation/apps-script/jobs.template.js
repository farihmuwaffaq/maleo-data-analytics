/**
 * Job definitions template.
 * Copy this structure into Code.gs's JOBS array, or load from here if you split files.
 *
 * Rules:
 *  - One job per output sheet.
 *  - sheetName is the destination tab (created if missing).
 *  - Manual columns (labels, paid metrics) must be placed to the RIGHT of the DB columns.
 *  - Use {{PLACEHOLDER}} tokens only in SQL files, not in production JOBS.
 */

const JOB_TEMPLATES = {
  ig_content_private: {
    name: "IG Content Private",
    sheetName: "update_own_ig_db",
    sql: `
SELECT *
FROM ig_content_private
WHERE toDate(date) BETWEEN '{{START_DATE}}' AND '{{END_DATE}}'
  AND username = '{{IG_USERNAME}}'
  AND timestamp = (SELECT MAX(timestamp) FROM ig_content_private WHERE username = '{{IG_USERNAME}}')
ORDER BY date ASC
`
  },
  tt_content_private: {
    name: "TikTok Content Private",
    sheetName: "update_own_tiktok_db",
    sql: `
SELECT *
FROM tt_content_private
WHERE toDate(date_posted) BETWEEN '{{START_DATE}}' AND '{{END_DATE}}'
  AND username = '{{TT_USERNAME}}'
  AND timestamp = (SELECT MAX(timestamp) FROM tt_content_private WHERE username = '{{TT_USERNAME}}')
ORDER BY date_posted ASC
`
  },
  ig_followers: {
    name: "IG Followers",
    sheetName: "ig_followers",
    sql: `
SELECT *
FROM ig_followers
WHERE date BETWEEN '{{START_DATE}}' AND '{{END_DATE}}'
  AND username = '{{IG_USERNAME}}'
ORDER BY date ASC
`
  },
  tt_followers: {
    name: "TikTok Followers",
    sheetName: "tt_followers",
    sql: `
SELECT *
FROM tt_channel_public
WHERE date BETWEEN '{{START_DATE}}' AND '{{END_DATE}}'
  AND unique_id = '{{TT_USERNAME}}'
ORDER BY date ASC
`
  }
};
