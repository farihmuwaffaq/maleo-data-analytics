-- Pattern: monthly breakdown using arrayJoin + arrayMap.
-- Builds a month spine so missing months still appear as rows.
WITH
    toDate('2026-01-01') AS start_date,
    toDate('2026-04-01') AS end_exclusive,
    dateDiff('month', start_date, end_exclusive) AS month_count
SELECT
    arrayJoin(
        arrayMap(i -> toStartOfMonth(addMonths(start_date, i)), range(month_count))
    ) AS month_start;
