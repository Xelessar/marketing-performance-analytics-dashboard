-- Top 10 and bottom 10 campaigns by ROAS (min. $1,000 spend to avoid noise
-- from low-volume campaigns) — the query behind "optimization opportunities".
WITH campaign_totals AS (
    SELECT
        p.campaign_id,
        c.campaign_name,
        c.platform,
        c.market,
        c.campaign_type,
        SUM(p.cost_usd)                                          AS cost_usd,
        SUM(p.conversions)                                       AS conversions,
        SUM(p.revenue_usd)                                       AS revenue_usd,
        ROUND(SUM(p.revenue_usd) / NULLIF(SUM(p.cost_usd), 0), 2) AS roas
    FROM campaign_performance p
    JOIN campaigns_dim c ON c.campaign_id = p.campaign_id
    GROUP BY p.campaign_id, c.campaign_name, c.platform, c.market, c.campaign_type
    HAVING SUM(p.cost_usd) >= 1000
)
SELECT * FROM (
    SELECT *, 'Top 10' AS segment FROM campaign_totals ORDER BY roas DESC LIMIT 10
)
UNION ALL
SELECT * FROM (
    SELECT *, 'Bottom 10' AS segment FROM campaign_totals ORDER BY roas ASC LIMIT 10
)
ORDER BY segment DESC, roas DESC;
