-- KPI summary by platform and month: the core table behind the dashboard's
-- platform-comparison view (impressions, clicks, CTR, cost, conversions,
-- CVR, CPA, revenue, ROAS).
SELECT
    strftime('%Y-%m', date)                                   AS month,
    platform,
    SUM(impressions)                                          AS impressions,
    SUM(clicks)                                                AS clicks,
    ROUND(SUM(clicks) * 1.0 / NULLIF(SUM(impressions), 0), 4)  AS ctr,
    ROUND(SUM(cost_usd), 2)                                    AS cost_usd,
    SUM(conversions)                                           AS conversions,
    ROUND(SUM(conversions) * 1.0 / NULLIF(SUM(clicks), 0), 4)  AS cvr,
    ROUND(SUM(cost_usd) / NULLIF(SUM(conversions), 0), 2)      AS cpa_usd,
    ROUND(SUM(revenue_usd), 2)                                 AS revenue_usd,
    ROUND(SUM(revenue_usd) / NULLIF(SUM(cost_usd), 0), 2)      AS roas
FROM campaign_performance
GROUP BY month, platform
ORDER BY month, platform;
