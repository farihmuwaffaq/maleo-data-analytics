SELECT
    f.product_id,
    p.product_name,
    p.category_id,
    SUM(f.views)               AS views,
    SUM(f.product_impressions) AS impressions,
    SUM(f.product_clicks)      AS clicks,
    SUM(f.orders)              AS orders,
    SUM(f.gmv)                 AS gmv,
    SUM(f.revenue)             AS revenue,
    SUM(f.refunds)             AS refunds,
    SUM(f.product_clicks) * 1.0 / NULLIF(SUM(f.product_impressions), 0) AS ctr,
    SUM(f.gmv) * 1000.0 / NULLIF(SUM(f.views), 0)                       AS gpm,
    SUM(f.orders) * 1.0 / NULLIF(SUM(f.product_clicks), 0)              AS click_to_order_rate,
    SUM(f.refunds) * 1.0 / NULLIF(SUM(f.gmv), 0)                        AS refund_rate
FROM silver.fact_content_performance f
LEFT JOIN silver.dim_product p ON f.product_id = p.product_id
GROUP BY 1, 2, 3
ORDER BY gmv DESC;
