"""
spot_check_raw.py
Prints the ORIGINAL rows from the raw Kaggle file for the 10 loans in
results/08_spot_check_sample.csv, before any cleaning.
Compare them by eye with the same loans in DB Browser (table "loans").

    python spot_check_raw.py
"""

import pandas as pd

RAW_FILE = "data/raw/accepted_2007_to_2018Q4.csv.gz"
COLS = ["id", "issue_d", "loan_amnt", "term", "int_rate", "grade",
        "loan_status", "annual_inc", "dti"]

ids = set(pd.read_csv("results/08_spot_check_sample.csv")["id"].astype(str))

found = []
for chunk in pd.read_csv(RAW_FILE, usecols=COLS, chunksize=100_000, dtype=str):
    found.append(chunk[chunk["id"].isin(ids)])

print(pd.concat(found).to_string(index=False))
