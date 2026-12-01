# Lending Club 2015 Loan Analysis in SQL

How did the 421,095 personal loans Lending Club issued in 2015 turn out? This project uses SQL (SQLite) to measure loan outcomes, default rates by grade, term and issue month (vintage), late-payment buckets, data quality, and whether a borrower's debt-to-income ratio predicts default.

All result tables below come from the CSV files in [`results/`](results/), so you can see the numbers without running anything.

## Data

- Source: [All Lending Club loan data](https://www.kaggle.com/datasets/wordsforthewise/lending-club) on Kaggle, file `accepted_2007_to_2018Q4.csv.gz` (2.26 million loans, 151 columns).
- I kept only loans issued in 2015 (421,095 rows) and 17 columns.
- The data is a snapshot from the end of 2018. Every 36-month loan from 2015 is finished, but about a third of 60-month loans are still being paid. Query 2 and Query 3 handle this.

**Definitions used in every query**
- Bad loan = status "Charged Off" or "Default".
- `default_pct` = bad loans / all loans.
- `default_pct_fin` = bad loans / finished loans only (Fully Paid, Charged Off, Default).

## How to run

```
pip install pandas
# put accepted_2007_to_2018Q4.csv.gz in data/raw/
python load_data.py      # builds data/lending_club_2015.db (about 2 minutes)
python run_queries.py    # runs every file in sql/ and writes results/*.csv
```

The database can also be opened in [DB Browser for SQLite](https://sqlitebrowser.org/) to run the queries by hand.

| File | What it does |
|---|---|
| `load_data.py` | Reads the raw file 100K rows at a time, keeps 2015 loans, turns "Dec-2015" into "2015-12" and " 36 months" into 36, saves to SQLite |
| `sql/01` to `sql/08` | One question per file, with comments |
| `run_queries.py` | Runs all SQL files, saves each result as a CSV |
| `spot_check_raw.py` | Prints the original raw rows for 10 sample loans, for checking by hand |

## 1. Loan status funnel

| loan_status | loans | % of all |
|---|---:|---:|
| Fully Paid | 299,742 | 71.18 |
| Charged Off | 75,803 | 18.00 |
| Current | 43,299 | 10.28 |
| Late (31-120 days) | 1,359 | 0.32 |
| In Grace Period | 612 | 0.15 |
| Late (16-30 days) | 279 | 0.07 |
| Default | 1 | 0.00 |

Close to one in five 2015 loans was charged off. SQL idea: a window function, `SUM(COUNT(*)) OVER ()`, gives the grand total on every row so each count can be turned into a percent.

## 2. Default rate by grade and term

| grade | term | loans | default_pct | default_pct_fin | % finished |
|---|---:|---:|---:|---:|---:|
| A | 36 | 70,132 | 5.42 | 5.42 | 99.98 |
| A | 60 | 3,204 | 5.71 | 10.33 | 55.31 |
| B | 36 | 91,783 | 11.89 | 11.90 | 99.94 |
| B | 60 | 25,823 | 11.69 | 19.87 | 58.83 |
| C | 36 | 77,457 | 19.43 | 19.44 | 99.96 |
| C | 60 | 43,110 | 19.49 | 30.89 | 63.08 |
| D | 36 | 32,740 | 26.20 | 26.22 | 99.91 |
| D | 60 | 29,914 | 29.03 | 41.81 | 69.43 |
| E | 36 | 9,450 | 32.81 | 32.84 | 99.93 |
| E | 60 | 25,498 | 34.74 | 46.39 | 74.88 |
| F | 36 | 1,363 | 42.33 | 42.40 | 99.85 |
| F | 60 | 8,454 | 42.78 | 52.80 | 81.04 |
| G | 36 | 248 | 45.56 | 46.12 | 98.79 |
| G | 60 | 1,919 | 47.63 | 55.36 | 86.03 |

Default rates rise steadily from A (about 5%) to G (about 46%), so the grades do sort borrowers by risk.

Term matters more than it first looks. For 60-month loans, `default_pct` already equals the 36-month rate while 30 to 45% of those loans are still running, so the final 60-month rate can only go higher. `default_pct_fin` overstates it, because loans that go bad finish early, so the true final rate is somewhere between the two columns. Either way, a 60-month loan is riskier than a 36-month loan of the same grade.

## 3. Default rate by vintage (issue month) and term

| issue_month | 36-mo default_pct | 60-mo default_pct | 60-mo default_pct_fin | 60-mo % current |
|---|---:|---:|---:|---:|
| 2015-01 | 14.88 | 25.64 | 34.27 | 24.21 |
| 2015-02 | 14.17 | 24.89 | 34.23 | 26.09 |
| 2015-03 | 15.40 | 25.62 | 36.13 | 27.74 |
| 2015-04 | 15.54 | 24.04 | 34.77 | 29.53 |
| 2015-05 | 15.23 | 25.08 | 36.28 | 29.55 |
| 2015-06 | 15.36 | 25.11 | 37.07 | 30.53 |
| 2015-07 | 14.62 | 25.09 | 37.18 | 31.03 |
| 2015-08 | 14.24 | 24.52 | 37.73 | 33.37 |
| 2015-09 | 14.94 | 24.07 | 37.23 | 33.53 |
| 2015-10 | 14.14 | 22.65 | 35.65 | 34.75 |
| 2015-11 | 14.76 | 22.92 | 36.66 | 35.69 |
| 2015-12 | 15.54 | 24.44 | 39.07 | 35.18 |

(Full table with loan counts: [`results/03_default_by_vintage_and_term.csv`](results/03_default_by_vintage_and_term.csv).)

The 36-month vintages are all finished, and their default rate is flat at 14% to 16% all year. So loan quality did not change much during 2015.

The 60-month vintages look better later in the year (22.7% in October vs 25.6% in January), but that is a timing effect, not better borrowers. Later vintages have had less time to go bad, and more of them are still current (35% vs 24%). Comparing cohorts at different ages without adjusting for this would give the wrong answer.

## 4. Late-payment buckets by grade

| grade | loans | late 16-30 | late 31-120 | % 16-30 | % 31-120 |
|---|---:|---:|---:|---:|---:|
| A | 73,336 | 3 | 19 | 0.004 | 0.026 |
| B | 117,606 | 38 | 213 | 0.032 | 0.181 |
| C | 120,567 | 103 | 448 | 0.085 | 0.372 |
| D | 62,654 | 58 | 312 | 0.093 | 0.498 |
| E | 34,948 | 59 | 268 | 0.169 | 0.767 |
| F | 9,817 | 17 | 80 | 0.173 | 0.815 |
| G | 2,167 | 1 | 19 | 0.046 | 0.877 |

Serious lateness (31-120 days) rises from 0.03% in grade A to 0.88% in grade G. The bucket totals (279 and 1,359) match the funnel in Query 1.

## 5. Data quality checks

| check | rows flagged |
|---|---:|
| missing int_rate / grade / loan_status / annual_inc | 0 |
| missing dti | 2 |
| missing emp_length | 23,817 |
| duplicate ids | 0 |
| int_rate > 40% or <= 0 | 0 |
| dti < 0 or > 100 | 9 |
| annual_inc = 0 | 2 |
| loan_amnt outside $1K-$40K | 0 |
| grade not A-G | 0 |
| issue month not in 2015 | 0 |

The data is clean overall. The one real gap is employment length, missing for 5.7% of loans. The 11 loans with a missing or impossible dti are left out of Queries 6 and 7. SQL idea: `UNION ALL` stacks many one-line checks into a single report.

## Spot check against the raw file

To make sure the loading and cleaning did not change any numbers, I compared 10 loans field by field against the original Kaggle file: issue date, amount, term, interest rate, grade, status, income, dti, and the cleaned issue month. The 10 loans come from [`sql/08_spot_check_sample.sql`](sql/08_spot_check_sample.sql), which picks them with a fixed formula so anyone gets the same 10. [`spot_check_raw.py`](spot_check_raw.py) prints the raw rows for comparison.

**Result: 10 of 10 matched on every field** after the two planned cleaning steps. "Jul-2015" became "2015-07", and the raw term `" 60 months"` (with a leading space) became the number 60. For example, loan 53101593 reads Jul-2015, $30,000, 60 months, 12.29%, grade C, Charged Off, $157,000 income, dti 12.02 in both places.

## 6. Insight: does debt-to-income predict default?

| dti bucket | loans | default_pct |
|---|---:|---:|
| 0-10 | 66,475 | 13.28 |
| 10-20 | 168,313 | 15.90 |
| 20-30 | 133,191 | 20.12 |
| 30+ | 53,105 | 25.27 |

Riskier grades might simply have higher dti, so Query 7 repeats this inside each grade (default %):

| grade | dti 0-10 | 10-20 | 20-30 | 30+ |
|---|---:|---:|---:|---:|
| A | 4.05 | 5.18 | 6.77 | 7.22 |
| B | 10.02 | 11.29 | 13.09 | 13.91 |
| C | 16.65 | 18.13 | 20.96 | 22.34 |
| D | 23.33 | 25.95 | 28.72 | 30.50 |
| E | 27.78 | 32.18 | 36.13 | 37.50 |
| F | 34.81 | 40.26 | 43.64 | 49.80 |
| G | 44.49 | 46.16 | 48.62 | 50.00 |

## Finding

**Borrowers with more debt compared to their income default more, even after accounting for Lending Club's own grade.** Default rises from 13% for borrowers with dti under 10 to 25% for dti over 30. It rises inside every single grade too: among grade A borrowers it goes from 4.1% to 7.2%. So dti carries risk information that the grade does not fully capture, and a lender could use it to price loans more accurately within each grade.

## Next step with Hive's data

With Hive's own data, I would look at first-payment default by marketing channel, to see which ways of finding customers bring in borrowers who miss their very first payment.

---

Built with Claude Code; I wrote or reviewed every query and verified results against the raw data.
