"""Loads the generated CSVs into a local SQLite warehouse for SQL analysis."""
import sqlite3
from pathlib import Path

import pandas as pd

DB_PATH = Path("data/marketing_analytics.db")


def main():
    campaigns = pd.read_csv("data/campaigns_dim.csv")
    performance = pd.read_csv("data/campaign_performance.csv", parse_dates=["date"])

    DB_PATH.unlink(missing_ok=True)
    conn = sqlite3.connect(DB_PATH)
    try:
        campaigns.to_sql("campaigns_dim", conn, index=False)
        performance.to_sql("campaign_performance", conn, index=False)
        conn.execute("CREATE INDEX idx_perf_date ON campaign_performance(date)")
        conn.execute("CREATE INDEX idx_perf_campaign ON campaign_performance(campaign_id)")
        conn.execute("CREATE INDEX idx_perf_platform ON campaign_performance(platform)")
        conn.commit()
    finally:
        conn.close()

    print(f"Loaded {len(campaigns)} campaigns and {len(performance):,} performance rows into {DB_PATH}")


if __name__ == "__main__":
    main()
