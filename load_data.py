"""
load_data.py
Reads the full Lending Club file, keeps only loans issued in 2015,
keeps only the columns we need, and saves them into a SQLite database.

Run it from the lending-club-sql folder:
    python load_data.py
"""

import sqlite3
import pandas as pd

RAW_FILE = "data/raw/accepted_2007_to_2018Q4.csv.gz"
DB_FILE = "data/lending_club_2015.db"

# Only these columns go into the database. The raw file has about 150.
COLUMNS = [
    "id", "loan_amnt", "term", "int_rate", "grade", "sub_grade",
    "issue_d", "loan_status", "annual_inc", "dti", "purpose",
    "home_ownership", "emp_length", "addr_state", "fico_range_low",
    "revol_util", "total_pymnt",
]

# Turns "Dec-2015" into "2015-12" so months sort in the right order.
MONTHS = {"Jan": "01", "Feb": "02", "Mar": "03", "Apr": "04", "May": "05", "Jun": "06",
          "Jul": "07", "Aug": "08", "Sep": "09", "Oct": "10", "Nov": "11", "Dec": "12"}


def clean(chunk):
    # Keep only loans issued in 2015.
    chunk = chunk[chunk["issue_d"].astype(str).str.endswith("-2015")].copy()

    # New column issue_month, for example "2015-12".
    chunk["issue_month"] = "2015-" + chunk["issue_d"].str[:3].map(MONTHS)

    # term looks like " 36 months". Keep just the number 36 or 60.
    chunk["term_months"] = chunk["term"].str.extract(r"(\d+)", expand=False).astype("Int64")
    chunk = chunk.drop(columns=["term"])

    # Rates are numbers in this file, but strip a "%" just in case.
    for col in ["int_rate", "revol_util"]:
        chunk[col] = pd.to_numeric(chunk[col].astype(str).str.replace("%", "").str.strip(),
                                   errors="coerce")
    return chunk


def main():
    conn = sqlite3.connect(DB_FILE)
    total = 0

    # chunksize=100_000 means pandas reads 100K rows at a time,
    # so the whole 1.6 GB file never has to fit in memory at once.
    reader = pd.read_csv(RAW_FILE, usecols=COLUMNS, chunksize=100_000, low_memory=False)
    for i, chunk in enumerate(reader):
        chunk = clean(chunk)
        # First chunk creates the table, later chunks add to it.
        chunk.to_sql("loans", conn, if_exists="replace" if i == 0 else "append", index=False)
        total += len(chunk)
        print(f"chunk {i + 1}: kept {len(chunk):,} rows (total {total:,})")

    conn.close()
    print(f"Done. {total:,} loans from 2015 saved to {DB_FILE}")


if __name__ == "__main__":
    main()
