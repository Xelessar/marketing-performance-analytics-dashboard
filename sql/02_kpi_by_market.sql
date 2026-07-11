-- KPI summary by market: supports the multi-market comparison view and
-- highlights where cost-per-acquisition is out of line with revenue return.
SELECT
    market,
    SUM(impressions)                                          AS impressions,
    SUM(clicks)                                                AS clicks,
    ROUND(SUM(cost_usd), 2)                                    AS cost_usd,
    SUM(conversions)                                           AS conversions,
    ROUND(SUM(cost_usd) / NULLIF(SUM(conversions), 0), 2)      AS cpa_usd,
    ROUND(SUM(revenue_usd), 2)                                 AS revenue_usd,
    ROUND(SUM(revenue_usd) / NULLIF(SUM(cost_usd), 0), 2)      AS roas
FROM campaign_performance
GROUP BY market
ORDER BY roas DESC;
