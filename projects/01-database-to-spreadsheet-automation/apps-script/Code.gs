/******************************************************
 * Maleo Apps Script Template
 * ClickHouse Cloud (HTTP API) -> Google Sheets
 *
 * What this script does:
 *  - Pulls data from ClickHouse using the HTTP API
 *  - Writes query results into specific Google Sheets tabs
 *  - Preserves manual columns placed to the right of DB columns
 *  - Runs on a daily time-driven trigger
 *
 * Required Script Properties (Project Settings > Script Properties):
 *  CH_HOST      = <clickhouse host, without https://>
 *  CH_DB        = <database name>
 *  CH_USER      = <username>
 *  CH_PASS      = <password>
 *  CH_HTTP_PORT = 8443  // if that fails, try 443
 *
 * Never hardcode credentials in this file.
 ******************************************************/

/** ---------- CONFIG ---------- */

const MALEO_TIMEZONE = "Asia/Jakarta";
const TRIGGER_FUNCTION = "daily_update_all_social";

// Edit this block per brand/project.
// Manual columns (labels, paid metrics, etc.) must live to the RIGHT of DB columns.
const JOBS = [
  {
    name: "IG Content Private",
    sheetName: "update_own_ig_db",
    sql: `
SELECT
    *
FROM
    ig_content_private
WHERE
    toDate(date) BETWEEN '2026-01-01' AND '2026-12-31'
    AND username = 'brand_a_id'
    AND timestamp = (
        SELECT MAX(timestamp)
        FROM ig_content_private
        WHERE username = 'brand_a_id'
    )
ORDER BY
    date ASC
`
  },
  {
    name: "TikTok Content Private",
    sheetName: "update_own_tiktok_db",
    sql: `
SELECT
    *
FROM
    tt_content_private
WHERE
    toDate(date_posted) BETWEEN '2026-01-01' AND '2026-12-31'
    AND username = 'brand_a.id'
    AND timestamp = (
        SELECT MAX(timestamp)
        FROM tt_content_private
        WHERE username = 'brand_a.id'
    )
ORDER BY
    date_posted ASC
`
  },
  {
    name: "IG Followers",
    sheetName: "ig_followers",
    sql: `
SELECT
    *
FROM
    ig_followers
WHERE
    date BETWEEN '2026-01-01' AND '2026-12-31'
    AND username = 'brand_a_id'
ORDER BY
    date ASC
`
  },
  {
    name: "TikTok Followers",
    sheetName: "tt_followers",
    sql: `
SELECT
    *
FROM
    tt_channel_public
WHERE
    date BETWEEN '2026-01-01' AND '2026-12-31'
    AND unique_id = 'brand_a.id'
ORDER BY
    date ASC
`
  }
];

/** ---------- SCRIPT PROPERTIES + CLICKHOUSE HELPERS ---------- */

function getChConfig_() {
  const props = PropertiesService.getScriptProperties();
  const host = props.getProperty("CH_HOST");
  const db = props.getProperty("CH_DB");
  const user = props.getProperty("CH_USER");
  const pass = props.getProperty("CH_PASS");
  const port = props.getProperty("CH_HTTP_PORT") || "8443";

  if (!host || !db || !user || !pass) {
    throw new Error(
      "CH config belum lengkap. Cek Script Properties: CH_HOST, CH_DB, CH_USER, CH_PASS, CH_HTTP_PORT."
    );
  }

  const baseUrl = `https://${host}:${port}/?database=${encodeURIComponent(db)}`;
  return { baseUrl, user, pass };
}

function chQueryJson_(sql) {
  const cfg = getChConfig_();
  const finalSql = `${sql.trim()}\nFORMAT JSON`;
  const auth = Utilities.base64Encode(`${cfg.user}:${cfg.pass}`);

  const resp = UrlFetchApp.fetch(cfg.baseUrl, {
    method: "post",
    contentType: "text/plain; charset=utf-8",
    payload: finalSql,
    headers: { Authorization: `Basic ${auth}` },
    muteHttpExceptions: true
  });

  const code = resp.getResponseCode();
  const text = resp.getContentText();

  if (code < 200 || code >= 300) {
    throw new Error(`ClickHouse HTTP error ${code}: ${text}`);
  }

  const json = JSON.parse(text);
  const headers = (json.meta || []).map(m => m.name);
  const rows = (json.data || []).map(obj => headers.map(h => obj[h]));
  return { headers, rows };
}

/** ---------- SHEET WRITER ---------- */

/**
 * Write DB result into a sheet.
 * Overwrites only DB columns, so manual columns to the right are kept.
 */
function writeToSheet_(sheetName, headers, rows) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sh = ss.getSheetByName(sheetName) || ss.insertSheet(sheetName);

  const dbCols = headers && headers.length ? headers.length : 0;
  if (dbCols === 0) return;

  const lastRow = sh.getLastRow();

  // Clear only old DB area; do not clear manual columns to the right.
  if (lastRow > 0) {
    sh.getRange(1, 1, lastRow, dbCols).clearContent();
  }

  sh.getRange(1, 1, 1, dbCols).setValues([headers]);
  sh.getRange(1, 1, 1, dbCols).setFontWeight("bold");
  sh.setFrozenRows(1);

  const dataRows = rows && rows.length ? rows.length : 0;
  if (dataRows > 0) {
    sh.getRange(2, 1, dataRows, dbCols).setValues(rows);
  }

  const expectedLastDataRow = 1 + dataRows;
  if (lastRow > expectedLastDataRow) {
    sh.getRange(expectedLastDataRow + 1, 1, lastRow - expectedLastDataRow, dbCols).clearContent();
  }

  sh.autoResizeColumns(1, dbCols);
}

/** ---------- JOB RUNNERS ---------- */

function runJob_(job) {
  const result = chQueryJson_(job.sql);
  writeToSheet_(job.sheetName, result.headers, result.rows);
  console.log(`${job.name} Done. Sheet: ${job.sheetName}. Rows: ${result.rows.length}. Cols: ${result.headers.length}.`);
}

function daily_update_all_social() {
  const lock = LockService.getScriptLock();
  if (!lock.tryLock(30 * 1000)) return;

  try {
    JOBS.forEach(runJob_);
  } finally {
    lock.releaseLock();
  }
}

/** ---------- TESTING ---------- */

function test_clickhouse_connection() {
  const result = chQueryJson_("SELECT 1 AS ok");
  writeToSheet_("connection_test", result.headers, result.rows);
  console.log("ClickHouse connection OK.");
}

function test_first_job_only() {
  runJob_(JOBS[0]);
}

/** ---------- TRIGGER SETUP ---------- */

function delete_existing_maleo_triggers_() {
  ScriptApp.getProjectTriggers().forEach(function(trigger) {
    const fn = trigger.getHandlerFunction();
    if (fn === TRIGGER_FUNCTION) {
      ScriptApp.deleteTrigger(trigger);
    }
  });
}

function create_daily_trigger_0930_wib_all() {
  delete_existing_maleo_triggers_();

  ScriptApp.newTrigger(TRIGGER_FUNCTION)
    .timeBased()
    .everyDays(1)
    .atHour(9)
    .nearMinute(30)
    .inTimezone(MALEO_TIMEZONE)
    .create();

  console.log(`Trigger created: daily around 09:30 WIB -> ${TRIGGER_FUNCTION}.`);
}

/** ---------- OPTIONAL MENU ---------- */

function onOpen() {
  SpreadsheetApp.getUi()
    .createMenu("Maleo Update")
    .addItem("Run all social update", "daily_update_all_social")
    .addItem("Test ClickHouse connection", "test_clickhouse_connection")
    .addItem("Create daily trigger 09:30 WIB", "create_daily_trigger_0930_wib_all")
    .addToUi();
}
