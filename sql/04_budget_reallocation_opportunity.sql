-- Flags platform/market combinations where budget share is out of line with
-- revenue share -- i.e. where shifting spend would likely improve blended ROAS.
-- (Directional signal for a budget conversation, not a formal marginal-ROAS model.)
WITH totals AS (
    SELECT SUM(cost_usd) AS total_cost, SUM(revenue_usd) AS total_revenue
    FROM campaign_performance
),
grouped AS (
    SELECT
        p.platform,
        p.market,
        SUM(p.cost_usd)    AS cost_usd,
        SUM(p.revenue_usd) AS revenue_usd
    FROM campaign_performance p
    GROUP BY p.platform, p.market
)
SELECT
    g.platform,
    g.market,
    ROUND(g.cost_usd, 2)                                    AS cost_usd,
    ROUND(g.cost_usd * 1.0 / t.total_cost, 4)                AS budget_share,
    ROUND(g.revenue_usd, 2)                                  AS revenue_usd,
    ROUND(g.revenue_usd * 1.0 / t.total_revenue, 4)          AS revenue_share,
    ROUND(
        (g.revenue_usd * 1.0 / t.total_revenue)
        - (g.cost_usd * 1.0 / t.total_cost), 4
    )                                                        AS share_gap,
    ROUND(g.revenue_usd / NULLIF(g.cost_usd, 0), 2)          AS roas
FROM grouped g
CROSS JOIN totals t
ORDER BY share_gap DESC;
