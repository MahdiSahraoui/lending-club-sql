"""
spot_check_raw.py
Checks the 10 loans in results/08_spot_check_sample.csv against the
ORIGINAL rows in the raw Kaggle file, field by field.
Saves the result to results/spot_check_comparison.csv.

    python spot_check_raw.py
"""

import pandas as pd

RAW_FILE = "data/raw/accepted_2007_to_2018Q4.csv.gz"
COLS = ["id", "issue_d", "loan_amnt", "term", "int_rate", "grade",
        "loan_status", "annual_inc", "dti"]
MONTHS = {"Jan": "01", "Feb": "02", "Mar": "03", "Apr": "04", "May": "05", "Jun": "06",
          "Jul": "07", "Aug": "08", "Sep": "09", "Oct": "10", "Nov": "11", "Dec": "12"}

# The 10 loans as they are in our cleaned database.
sample = pd.read_csv("results/08_spot_check_sample.csv", dtype=str).set_index("id")

# Find the same 10 loans in the raw file (read 100K rows at a time).
found = []
for chunk in pd.read_csv(RAW_FILE, usecols=COLS, chunksize=100_000, dtype=str):
    found.append(chunk[chunk["id"].isin(sample.index)])
raw = pd.concat(found).set_index("id")

rows = []
for loan_id in sample.index:
    r = raw.loc[loan_id]      # raw row
    s = sample.loc[loan_id]   # cleaned row
    checks = {
        # Numbers: compare as numbers, so "30000" and "30000.0" count as equal.
        "loan_amnt":   float(r["loan_amnt"]) == float(s["loan_amnt"]),
        "int_rate":    float(r["int_rate"]) == float(s["int_rate"]),
        "annual_inc":  float(r["annual_inc"]) == float(s["annual_inc"]),
        "dti":         float(r["dti"]) == float(s["dti"]),
        # Text: must be exactly the same.
        "issue_d":     r["issue_d"] == s["issue_d"],
        "grade":       r["grade"] == s["grade"],
        "loan_status": r["loan_status"] == s["loan_status"],
        # Cleaned fields: " 60 months" should become 60, "Jul-2015" should become "2015-07".
        "term":        int(r["term"].split()[0]) == int(s["term_months"]),
        "issue_month": "2015-" + MONTHS[r["issue_d"][:3]] == s["issue_month"],
    }
    failed = [name for name, ok in checks.items() if not ok]
    rows.append({"id": loan_id, "raw_issue_d": r["issue_d"], "clean_issue_month": s["issue_month"],
                 "raw_term": r["term"], "clean_term_months": s["term_months"],
                 "fields_checked": len(checks), "fields_matched": len(checks) - len(failed),
                 "result": "MATCH" if not failed else "MISMATCH: " + ", ".join(failed)})

result = pd.DataFrame(rows)
result.to_csv("results/spot_check_comparison.csv", index=False)
print(result.to_string(index=False))
print(f"\n{(result['result'] == 'MATCH').sum()} of {len(result)} loans matched on all fields")
