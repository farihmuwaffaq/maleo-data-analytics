SELECT
    c.content_pillar,
    c.template,
    COUNT(DISTINCT f.content_id)        AS n_content,
    SUM(f.views)                        AS views,
    SUM(f.product_impressions)          AS impressions,
    SUM(f.product_clicks)               AS clicks,
    SUM(f.orders)                       AS orders,
    SUM(f.gmv)                          AS gmv,
    SUM(f.product_clicks) * 1.0 / NULLIF(SUM(f.product_impressions), 0) AS ctr,
    SUM(f.gmv) * 1000.0 / NULLIF(SUM(f.views), 0)                       AS gpm,
    SUM(f.engagement_total) * 1.0 / NULLIF(SUM(f.views), 0)             AS engagement_rate,
    SUM(f.completed_views) * 1.0 / NULLIF(SUM(f.views), 0)              AS completion_rate
FROM silver.fact_content_performance f
LEFT JOIN silver.dim_content c ON f.content_id = c.content_id
GROUP BY 1, 2
ORDER BY gpm DESC;
