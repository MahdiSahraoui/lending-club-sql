"""
export_powerbi.py
Saves the three CSV files the Power BI dashboard uses, in powerbi/.

    python export_powerbi.py
"""

import os
import sqlite3
import pandas as pd

DB_FILE = "data/lending_club_2015.db"

# One row per loan. The bands and the meaning of "defaulted" are the same as in
# sql/06, sql/07 and sql/09. Loans with a missing or impossible dti are kept
# with the label "Unknown", so the total number of loans stays right.
LOANS_SQL = """
SELECT
    id AS loan_id,
    grade,
    CASE
        WHEN fico_range_low < 680 THEN '1) 660-679'
        WHEN fico_range_low < 700 THEN '2) 680-699'
        WHEN fico_range_low < 740 THEN '3) 700-739'
        ELSE                           '4) 740+'
    END AS fico_band,
    CASE
        WHEN dti IS NULL OR dti < 0 OR dti > 100 THEN '5) Unknown'
        WHEN dti < 10 THEN '1) 0-10'
        WHEN dti < 20 THEN '2) 10-20'
        WHEN dti < 30 THEN '3) 20-30'
        ELSE               '4) 30+'
    END AS dti_band,
    term_months,
    issue_month || '-01' AS origination_month,   -- first day of the month, so it is a real date
    CAST(loan_amnt AS INTEGER) AS loan_amount,
    CASE WHEN loan_status IN ('Charged Off', 'Default') THEN 'Yes' ELSE 'No' END AS defaulted
FROM loans
ORDER BY id
"""

os.makedirs("powerbi", exist_ok=True)

# 1. loans
conn = sqlite3.connect(DB_FILE)
loans = pd.read_sql(LOANS_SQL, conn)
conn.close()
loans.to_csv("powerbi/loans.csv", index=False)

# 2. grades: one row per grade. risk_group is my own simple grouping,
# not an official Lending Club label.
grades = pd.DataFrame({
    "grade": ["A", "B", "C", "D", "E", "F", "G"],
    "grade_order": [1, 2, 3, 4, 5, 6, 7],
    "risk_group": ["Lower", "Lower", "Middle", "Middle", "Higher", "Higher", "Higher"],
})
grades.to_csv("powerbi/grades.csv", index=False)

# 3. dates: one row per day of 2015. Power BI wants a date table with no gaps.
days = pd.Series(pd.date_range("2015-01-01", "2015-12-31"))
dates = pd.DataFrame({
    "date": days.dt.strftime("%Y-%m-%d"),
    "year": days.dt.year,
    "quarter": "Q" + days.dt.quarter.astype(str),
    "month_number": days.dt.month,
    "month_name": days.dt.strftime("%b"),
})
dates.to_csv("powerbi/dates.csv", index=False)

for name, table in [("loans", loans), ("grades", grades), ("dates", dates)]:
    print(f"powerbi/{name}.csv: {len(table):,} rows")
