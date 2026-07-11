"""Runs each SQL query in sql/ against the SQLite warehouse and exports the
result as a CSV in exports/ -- these CSVs are what the Looker Studio
dashboard connects to."""
import sqlite3
from pathlib import Path

import pandas as pd

DB_PATH = Path("data/marketing_analytics.db")
SQL_DIR = Path("sql")
EXPORT_DIR = Path("exports")


def main():
    EXPORT_DIR.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    try:
        for sql_file in sorted(SQL_DIR.glob("*.sql")):
            query = sql_file.read_text()
            df = pd.read_sql_query(query, conn)
            out_path = EXPORT_DIR / f"{sql_file.stem}.csv"
            df.to_csv(out_path, index=False)
            print(f"{sql_file.name:45s} -> {out_path}  ({len(df)} rows)")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
