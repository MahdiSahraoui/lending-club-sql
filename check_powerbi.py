"""
check_powerbi.py
Checks the Power BI CSV files against the database and the saved SQL results.

    python check_powerbi.py
"""

import sqlite3
import pandas as pd

loans = pd.read_csv("powerbi/loans.csv")
grades = pd.read_csv("powerbi/grades.csv")
dates = pd.read_csv("powerbi/dates.csv")
loans["bad"] = (loans["defaulted"] == "Yes").astype(int)

# Row count, unique ids and loan amounts against the database.
conn = sqlite3.connect("data/lending_club_2015.db")
db_rows, db_amount = conn.execute("SELECT COUNT(*), SUM(loan_amnt) FROM loans").fetchone()
conn.close()
print(f"rows:         CSV {len(loans):,} | database {db_rows:,} | match: {len(loans) == db_rows}")
print(f"unique ids:   {loans['loan_id'].nunique():,} | match: {loans['loan_id'].nunique() == db_rows}")
print(f"loan amount:  CSV ${loans['loan_amount'].sum():,} | database ${db_amount:,.0f} | match: {loans['loan_amount'].sum() == db_amount}")
print(f"empty cells:  {loans.isna().sum().sum()}")

# Every loan must find its grade and its date in the two small tables.
print("all grades found in grades.csv:", loans["grade"].isin(grades["grade"]).all())
print("all months found in dates.csv: ", loans["origination_month"].isin(dates["date"]).all())

# Default rate by grade. Query 2 is split by term, so add its two terms together first.
q2 = pd.read_csv("results/02_default_by_grade_and_term.csv").groupby("grade")[["loans", "bad_loans"]].sum()
by_grade = loans.groupby("grade")["bad"].agg(csv_loans="count", csv_bad="sum")
by_grade["sql_loans"] = q2["loans"]
by_grade["sql_bad"] = q2["bad_loans"]
by_grade["csv_default_pct"] = (100 * by_grade["csv_bad"] / by_grade["csv_loans"]).round(2)
by_grade["sql_default_pct"] = (100 * by_grade["sql_bad"] / by_grade["sql_loans"]).round(2)
by_grade["match"] = (by_grade["csv_loans"] == by_grade["sql_loans"]) & (by_grade["csv_bad"] == by_grade["sql_bad"])
print("\nDefault rate by grade:")
print(by_grade.to_string())


def compare(name, result_file, csv_columns, result_columns):
    """Group the CSV the same way as a saved result and compare every row."""
    mine = loans.groupby(csv_columns)["bad"].agg(["count", "sum"])
    saved = pd.read_csv(f"results/{result_file}").set_index(result_columns)
    ok = 0
    for key, row in saved.iterrows():
        count, bad = mine.loc[key]
        # 0.0051 allows for the rounding to 2 decimals in the saved results.
        if count == row["loans"] and abs(100 * bad / count - row["default_pct"]) < 0.0051:
            ok += 1
    print(f"{name}: {ok} of {len(saved)} rows match")


print()
loans["month"] = loans["origination_month"].str[:7]
compare("Query 2, grade and term ", "02_default_by_grade_and_term.csv", ["grade", "term_months"], ["grade", "term_months"])
compare("Query 3, month and term ", "03_default_by_vintage_and_term.csv", ["month", "term_months"], ["issue_month", "term_months"])
compare("Query 6, dti band       ", "06_default_by_dti.csv", "dti_band", "dti_bucket")
compare("Query 7, grade and dti  ", "07_default_by_dti_within_grade.csv", ["grade", "dti_band"], ["grade", "dti_bucket"])
compare("Query 9, grade and FICO ", "09_default_by_fico_within_grade.csv", ["grade", "fico_band"], ["grade", "fico_bucket"])
print("loans with unknown dti (left out of queries 6 and 7):", (loans["dti_band"] == "5) Unknown").sum())
print(f"overall: {loans['bad'].sum():,} defaults, {100 * loans['bad'].mean():.2f}%")
