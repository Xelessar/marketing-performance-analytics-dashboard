# Marketing Performance Analytics Dashboard

A self-directed portfolio project: an end-to-end SQL + dashboard workflow for
analyzing multi-platform digital advertising performance — built to
demonstrate SQL-based analysis, KPI design, and stakeholder-facing
dashboarding on top of existing hands-on experience with Google Ads, GA4,
and campaign management.

> **Data disclosure:** this project uses a **synthetic dataset** (generated
> in `scripts/generate_data.py`), not real client or employer data. Platform
> CTR/CVR/CPC distributions are tuned to sit near published industry
> benchmarks so the resulting KPIs are realistic, but no real advertiser
> account or confidential data was used. This is disclosed upfront so the
> project can be discussed honestly in an interview.

## Objective

Turn raw multi-platform campaign data into a reporting framework that
answers three questions a marketing/account team actually asks:

1. Which platforms and markets are delivering the best return on ad spend?
2. Where is budget misallocated relative to where the revenue is coming from?
3. Which individual campaigns are outperforming or underperforming, and by how much?

## Architecture

```
generate_data.py  -->  campaign_performance.csv / campaigns_dim.csv
        |
        v
load_to_sqlite.py -->  data/marketing_analytics.db (SQLite)
        |
        v
   sql/*.sql       -->  KPI queries (aggregation, joins, window functions)
        |
        v
export_kpis.py     -->  exports/*.csv  -->  Looker Studio dashboard
```

SQLite was used as the local warehouse to keep the project runnable without
cloud dependencies; the SQL itself (aggregations, joins, `LAG()` window
functions) is written in standard ANSI SQL and translates directly to
BigQuery/PostgreSQL with minimal changes.

## Dataset

- **60 campaigns** across 4 platforms (Google Ads, Meta, TikTok Ads,
  Microsoft Advertising), 5 markets (Turkey, Poland, Germany, UK, US), and
  5 campaign types (Search, Display, Shopping, Video, Social)
- **~21,900 daily performance rows** (Aug 2025 – Jul 2026), with a holiday
  seasonality bump (Nov/Dec) and a January dip built into the simulation

## SQL Highlights

- `01_kpi_by_platform_month.sql` — CTR, CVR, CPA, ROAS by platform and month
- `02_kpi_by_market.sql` — market-level performance ranked by ROAS
- `03_top_bottom_campaigns_roas.sql` — top/bottom 10 campaigns by ROAS (CTE + `UNION ALL`, spend-floor filter to avoid low-volume noise)
- `04_budget_reallocation_opportunity.sql` — flags platform/market combinations where **budget share** diverges from **revenue share** (CTE + `CROSS JOIN`)
- `05_mom_conversion_trend.sql` — month-over-month conversion trend using `LAG()` window function

## Key Insights (from the synthetic dataset)

- **Market ROAS ranged from 1.70x (Turkey) to 3.57x (United States)** —
  a ~2x spread that would justify a budget conversation in a real account review.
- **Meta/Turkey is the clearest reallocation candidate**: 12.3% of budget
  share vs. only 6.0% of revenue share (ROAS 1.37x, well below the account
  blended average) — the largest share-gap in the dataset.
- **Google Ads/UK and Microsoft Advertising/US** show the opposite pattern —
  under-invested relative to the revenue they return (ROAS 4.26x and 5.08x
  respectively) — the strongest candidates for incremental budget.

## Dashboard

The CSVs in `exports/` are structured as flat, dashboard-ready tables
(one row per platform×month, market, or campaign) so they connect directly
to **Looker Studio** via Google Sheets or file upload, with no further
transformation needed.

**Live dashboard:** https://datastudio.google.com/u/0/reporting/8967f2d7-ce5c-47ee-a0b4-a170ae68c41a/page/Lme3F

## Tools & Technologies

Python (pandas, NumPy, Faker for data simulation), SQL (SQLite, ANSI-standard),
Looker Studio, data visualization, KPI/dashboard design.

## How to Run

```bash
python -m venv .venv && source .venv/Scripts/activate  # or .venv/bin/activate on macOS/Linux
pip install -r requirements.txt
python scripts/generate_data.py
python scripts/load_to_sqlite.py
python scripts/export_kpis.py
```
