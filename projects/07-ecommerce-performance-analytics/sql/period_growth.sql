WITH monthly AS (
    SELECT
        SUBSTR(CAST(date AS VARCHAR), 1, 7) AS period,
        SUM(revenue) AS revenue
    FROM silver.fact_content_performance
    GROUP BY 1
)
SELECT
    period,
    revenue,
    LAG(revenue) OVER (ORDER BY period) AS previous_revenue,
    (revenue - LAG(revenue) OVER (ORDER BY period)) * 1.0
        / NULLIF(LAG(revenue) OVER (ORDER BY period), 0) AS growth
FROM monthly
ORDER BY period;
