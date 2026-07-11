-- Month-over-month conversion and ROAS trend using a window function (LAG)
-- to compute % change -- the query behind the dashboard's trend line + callout.
WITH monthly AS (
    SELECT
        strftime('%Y-%m', date) AS month,
        SUM(conversions)         AS conversions,
        SUM(cost_usd)            AS cost_usd,
        SUM(revenue_usd)         AS revenue_usd
    FROM campaign_performance
    GROUP BY month
)
SELECT
    month,
    conversions,
    ROUND(revenue_usd / NULLIF(cost_usd, 0), 2)                              AS roas,
    LAG(conversions) OVER (ORDER BY month)                                   AS prev_month_conversions,
    ROUND(
        (conversions - LAG(conversions) OVER (ORDER BY month)) * 100.0
        / NULLIF(LAG(conversions) OVER (ORDER BY month), 0), 1
    )                                                                        AS conversions_mom_pct
FROM monthly
ORDER BY month;
