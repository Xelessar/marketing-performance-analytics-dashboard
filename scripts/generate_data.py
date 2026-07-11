"""
Generates a synthetic multi-platform digital advertising performance dataset.

The distributions (CTR by platform, CVR by campaign type, seasonal spend curve)
are hand-tuned to resemble realistic Google Ads / Meta / TikTok / Microsoft Ads
benchmarks, not pulled from any real advertiser account.
"""
import numpy as np
import pandas as pd
from faker import Faker

SEED = 42
rng = np.random.default_rng(SEED)
fake = Faker()
Faker.seed(SEED)

PLATFORMS = ["Google Ads", "Meta", "TikTok Ads", "Microsoft Advertising"]
MARKETS = ["Turkey", "Poland", "Germany", "United Kingdom", "United States"]
CAMPAIGN_TYPES = ["Search", "Display", "Shopping", "Video", "Social"]

# Rough realistic CTR/CVR ranges per platform (mean, std) — tuned to sit near
# published industry benchmarks so downstream KPIs look plausible.
PLATFORM_CTR = {
    "Google Ads": (0.035, 0.010),
    "Meta": (0.012, 0.004),
    "TikTok Ads": (0.010, 0.004),
    "Microsoft Advertising": (0.028, 0.008),
}
PLATFORM_CVR = {
    "Google Ads": (0.045, 0.015),
    "Meta": (0.020, 0.008),
    "TikTok Ads": (0.015, 0.007),
    "Microsoft Advertising": (0.040, 0.012),
}
PLATFORM_CPC = {  # avg cost-per-click in USD
    "Google Ads": (1.20, 0.35),
    "Meta": (0.80, 0.25),
    "TikTok Ads": (0.65, 0.20),
    "Microsoft Advertising": (1.05, 0.30),
}
AOV_BY_MARKET = {  # average order value in USD, used to derive revenue/ROAS
    "Turkey": 45,
    "Poland": 55,
    "Germany": 90,
    "United Kingdom": 95,
    "United States": 110,
}

N_CAMPAIGNS = 60
MONTHS = pd.date_range("2025-08-01", "2026-07-01", freq="MS")


def make_campaigns(n=N_CAMPAIGNS):
    rows = []
    for i in range(n):
        platform = rng.choice(PLATFORMS)
        market = rng.choice(MARKETS)
        ctype = rng.choice(CAMPAIGN_TYPES)
        rows.append(
            {
                "campaign_id": f"CMP-{i+1:04d}",
                "campaign_name": f"{market[:2].upper()}-{ctype}-{fake.word().capitalize()}-{i+1:04d}",
                "platform": platform,
                "market": market,
                "campaign_type": ctype,
                "monthly_budget_usd": round(rng.uniform(2000, 40000), 2),
            }
        )
    return pd.DataFrame(rows)


def simulate_daily_performance(campaigns: pd.DataFrame) -> pd.DataFrame:
    records = []
    for _, camp in campaigns.iterrows():
        ctr_mean, ctr_std = PLATFORM_CTR[camp.platform]
        cvr_mean, cvr_std = PLATFORM_CVR[camp.platform]
        cpc_mean, cpc_std = PLATFORM_CPC[camp.platform]
        aov = AOV_BY_MARKET[camp.market]

        for month_start in MONTHS:
            # Seasonal multiplier: Nov/Dec bump (holiday demand), Jan dip.
            month_num = month_start.month
            seasonal = 1.0
            if month_num in (11, 12):
                seasonal = 1.35
            elif month_num == 1:
                seasonal = 0.8

            days_in_month = pd.Period(month_start, freq="M").days_in_month
            daily_budget = (camp.monthly_budget_usd * seasonal) / days_in_month

            for day in range(days_in_month):
                date = month_start + pd.Timedelta(days=day)
                cpc = max(0.10, rng.normal(cpc_mean, cpc_std))
                clicks = max(0, int(daily_budget / cpc))
                ctr = max(0.001, rng.normal(ctr_mean, ctr_std))
                impressions = int(clicks / ctr) if ctr > 0 else 0
                cvr = max(0.001, rng.normal(cvr_mean, cvr_std))
                conversions = np.random.binomial(clicks, min(cvr, 0.95)) if clicks > 0 else 0
                cost = round(clicks * cpc, 2)
                revenue = round(conversions * aov * rng.uniform(0.85, 1.25), 2)

                records.append(
                    {
                        "date": date.strftime("%Y-%m-%d"),
                        "campaign_id": camp.campaign_id,
                        "campaign_name": camp.campaign_name,
                        "platform": camp.platform,
                        "market": camp.market,
                        "campaign_type": camp.campaign_type,
                        "impressions": impressions,
                        "clicks": clicks,
                        "cost_usd": cost,
                        "conversions": conversions,
                        "revenue_usd": revenue,
                    }
                )
    return pd.DataFrame(records)


def main():
    campaigns = make_campaigns()
    campaigns.to_csv("data/campaigns_dim.csv", index=False)

    performance = simulate_daily_performance(campaigns)
    performance.to_csv("data/campaign_performance.csv", index=False)

    print(f"Generated {len(campaigns)} campaigns")
    print(f"Generated {len(performance):,} daily performance rows")
    print(f"Date range: {performance['date'].min()} -> {performance['date'].max()}")


if __name__ == "__main__":
    main()
