SELECT
    c.content_pillar,
    SUM(f.views)               AS views,
    SUM(f.product_impressions) AS product_impressions,
    SUM(f.product_clicks)      AS product_clicks,
    SUM(f.orders)              AS orders,
    SUM(f.gmv)                 AS gmv,
    SUM(f.product_impressions) * 1.0 / NULLIF(SUM(f.views), 0)     AS impression_per_view,
    SUM(f.product_clicks) * 1.0 / NULLIF(SUM(f.product_impressions), 0) AS ctr,
    SUM(f.orders) * 1.0 / NULLIF(SUM(f.product_clicks), 0)          AS click_to_order_rate,
    SUM(f.gmv) * 1.0 / NULLIF(SUM(f.views), 0)                      AS gmv_per_view
FROM silver.fact_content_performance f
LEFT JOIN silver.dim_content c ON f.content_id = c.content_id
GROUP BY 1
ORDER BY gmv DESC;
