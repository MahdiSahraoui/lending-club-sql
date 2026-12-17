# Lending Club 2015 Loan Analysis in SQL

How did the 421,095 personal loans Lending Club issued in 2015 turn out? This project uses SQL (SQLite) to measure loan outcomes, default rates by grade, term and issue month (vintage), late-payment buckets, data quality, and whether a borrower's debt-to-income ratio predicts default.

All result tables below come from the CSV files in [`results/`](results/), so you can see the numbers without running anything.

## Key findings

- **Grades sort risk well.** Default rises from 5% in grade A to 47% in grade G.
- **60-month loans look riskier than 36-month loans of the same grade.** Their default rates are already close to or above the 36-month rates, and 14% to 45% of them (depending on grade) were still running when the data ends.
- **Debt-to-income (dti) predicts default, even within each grade.** Overall, default goes from 13% for dti under 10 to 25% for dti of 30 or more. Grade G has few loans, so its pattern is less certain.
- **FICO score also adds information within a grade.** In grades A to E, default falls at every step up in FICO score.

![Default rate by grade for 36-month and 60-month loans](results/default_by_grade_and_term.svg)

The dashed line counts only finished 60-month loans. The final 60-month rate is probably between the two orange lines (see section 2).

## Power BI dashboard

![Power BI dashboard of Lending Club 2015 default rates](powerbi/dashboard.png)

I built this one-page dashboard in Power BI Desktop from the same database. Slicers for grade and term update every chart. To explore it, download [`powerbi/lending_club_dashboard.pbix`](powerbi/lending_club_dashboard.pbix) and open it in Power BI Desktop (free, Windows).

- **Model:** a star schema, with one loans table connected to a small grades table and a date table.
- **Measures (DAX):** total loans, total defaults, and default rate = defaults / loans.
- **Checks:** [`check_powerbi.py`](check_powerbi.py) compares the exported data with the database and the SQL results. I also compared the finished dashboard with the SQL results under five slicer settings, and all matched.

The matrix leaves out the 11 loans with a missing or impossible dti, the same as Queries 6 and 7.

## Data

- Source: [All Lending Club loan data](https://www.kaggle.com/datasets/wordsforthewise/lending-club) on Kaggle, file `accepted_2007_to_2018Q4.csv.gz` (2.26 million loans, 151 columns).
- I kept only loans issued in 2015 (421,095 rows) and 11 columns.
- The data is a snapshot from the end of 2018. Almost every 36-month loan from 2015 is finished (99.95%), but about a third of 60-month loans are still being paid. Query 2 and Query 3 handle this.

**Definitions used in the default-rate queries (2, 3, 6, 7, 9)**
- Bad loan = status "Charged Off" or "Default".
- `default_pct` = bad loans / all loans.
- `default_pct_fin` = bad loans / finished loans only (Fully Paid, Charged Off, Default).

## How to run

```
pip install -r requirements.txt
# put accepted_2007_to_2018Q4.csv.gz in data/raw/
python load_data.py      # builds data/lending_club_2015.db (under a minute)
python run_queries.py    # runs every file in sql/, writes one CSV per query to results/
python spot_check_raw.py # checks 10 loans against the raw file, writes results/spot_check_comparison.csv
python make_chart.py     # draws results/default_by_grade_and_term.svg
python export_powerbi.py # writes the three CSV files for the dashboard to powerbi/
python check_powerbi.py  # compares those files with the database and results/
```

The database can also be opened in [DB Browser for SQLite](https://sqlitebrowser.org/) to run the queries by hand.

| File | What it does |
|---|---|
| `load_data.py` | Reads the raw file 100K rows at a time, keeps 2015 loans, turns "Dec-2015" into "2015-12" and " 36 months" into 36, saves to SQLite |
| `sql/01` to `sql/09` | One question per file, with comments |
| `run_queries.py` | Runs all SQL files, saves each result as a CSV |
| `spot_check_raw.py` | Compares 10 sample loans field by field with the raw file, saves `results/spot_check_comparison.csv` |
| `make_chart.py` | Draws the chart at the top from the Query 2 results |
| `export_powerbi.py` | Saves the loans, grades and dates tables for Power BI (`loans.csv` is too big to keep in the repo, so this rebuilds it) |
| `check_powerbi.py` | Checks those three files against the database and the SQL results |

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

Close to one in five 2015 loans was charged off. Nearly all bad loans are "Charged Off": only 1 loan has the status "Default". SQL idea: a window function, `SUM(COUNT(*)) OVER ()`, gives the grand total on every row so each count can be turned into a percent.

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

Default rates rise steadily from A (about 5%) to G (about 47%), so the grades do sort borrowers by risk.

Term matters more than it first looks. For 60-month loans, `default_pct` is already close to or above the 36-month rate while 14% to 45% of those loans (depending on grade) are still running, so the final 60-month rate can only go higher. `default_pct_fin` overstates it, because loans that go bad finish early, so the true final rate is probably between the two columns. This points to 60-month loans being riskier than 36-month loans of the same grade. The one grade where the 60-month rate is still lower is B (11.69% vs 11.89%), and 41% of those 60-month loans are still running.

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

The 36-month vintages are almost all finished (at most 0.15% still current in any month), and their default rate is flat at 14% to 16% all year. So loan quality did not change much during 2015.

The 60-month vintages look better later in the year (22.7% in October vs 25.6% in January), but that does not show better borrowers. Later vintages have had less time to go bad, and more of them are still current (35% vs 24%). Comparing cohorts at different ages without adjusting for this can give the wrong answer.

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

## 5b. Spot check against the raw file

To make sure the loading and cleaning did not change any numbers, 10 loans were compared field by field against the original Kaggle file: issue date, amount, term, interest rate, grade, status, income, dti, and the cleaned issue month. The 10 loans come from [`sql/08_spot_check_sample.sql`](sql/08_spot_check_sample.sql), which picks them with a fixed formula so anyone gets the same 10. [`spot_check_raw.py`](spot_check_raw.py) finds the same loans in the raw file, checks all 9 fields, and saves the result to [`results/spot_check_comparison.csv`](results/spot_check_comparison.csv).

**Result: 10 of 10 matched on every field** after the two planned cleaning steps. "Jul-2015" became "2015-07", and the raw term `" 60 months"` (with a leading space) became the number 60. For example, loan 53101593 reads Jul-2015, $30,000, 60 months, 12.29%, grade C, Charged Off, $157,000 income, dti 12.02 in both places.

## 6. Insight: does debt-to-income predict default?

| dti bucket | loans | default_pct |
|---|---:|---:|
| 0-10 | 66,475 | 13.28 |
| 10-20 | 168,313 | 15.90 |
| 20-30 | 133,191 | 20.12 |
| 30+ | 53,105 | 25.27 |

Riskier grades might simply have higher dti, so Query 7 repeats this inside each grade. Each cell shows default %, with the number of loans in brackets:

| grade | 0-10 | 10-20 | 20-30 | 30+ |
|---|---:|---:|---:|---:|
| A | 4.05 (16,246) | 5.18 (34,583) | 6.77 (19,708) | 7.22 (2,799) |
| B | 10.02 (20,743) | 11.29 (50,590) | 13.09 (36,202) | 13.91 (10,071) |
| C | 16.65 (16,990) | 18.13 (46,723) | 20.96 (39,913) | 22.34 (16,939) |
| D | 23.33 (7,384) | 25.95 (20,919) | 28.72 (20,648) | 30.50 (13,697) |
| E | 27.78 (3,823) | 32.18 (11,435) | 36.13 (12,161) | 37.50 (7,526) |
| F | 34.81 (1,017) | 40.26 (3,281) | 43.64 (3,726) | 49.80 (1,793) |
| G | 44.49 (272) | 46.16 (782) | 48.62 (833) | 50.00 (280) |

**Small cells:** grade G has only 272 to 833 loans per cell. The 50.00% for G with dti 30+ is exactly 140 bad loans out of 280. The gap between the lowest and highest dti cells in grade G (44.49% vs 50.00%) is small enough to be chance. Grades A to F have over 1,000 loans in every cell.

## 7. Does FICO still predict default within the same grade?

Query 9 ([`sql/09_default_by_fico_within_grade.sql`](sql/09_default_by_fico_within_grade.sql)) uses the same method with the borrower's FICO credit score. Each cell shows default %, with the number of loans in brackets:

| grade | 660-679 | 680-699 | 700-739 | 740+ |
|---|---:|---:|---:|---:|
| A | 8.09 (6,364) | 6.94 (15,902) | 5.42 (31,180) | 3.40 (19,890) |
| B | 13.05 (39,051) | 12.53 (32,100) | 10.83 (36,468) | 8.66 (9,987) |
| C | 20.90 (52,989) | 19.52 (35,222) | 17.04 (27,781) | 16.74 (4,575) |
| D | 28.88 (31,322) | 27.10 (18,130) | 25.15 (11,746) | 23.83 (1,456) |
| E | 35.51 (18,022) | 33.87 (10,251) | 31.48 (5,947) | 29.40 (728) |
| F | 44.67 (5,348) | 41.74 (2,798) | 37.84 (1,472) | 40.20 (199) |
| G | 49.17 (1,267) | 45.38 (584) | 43.80 (274) | 45.24 (42) |

Yes for grades A to E: default falls at every step up in FICO score. In grade A it goes from 8.09% (660-679) to 3.40% (740+). In grades F and G it falls until the 740+ group, then ticks up, but those two cells have only 199 and 42 loans, so they say little.

## Finding

**Borrowers with more debt compared to their income default more, even after accounting for Lending Club's own grade.** Default rises from 13% for borrowers with dti under 10 to 25% for dti over 30. It rises inside every grade too: among grade A borrowers it goes from 4.1% to 7.2%. Grade G is the weakest evidence because it has few loans. So dti carries risk information that the grade does not fully capture, and a lender could test using it to price loans more accurately within each grade.

---

Built with Claude Code; I wrote or reviewed every query and verified results against the raw data.
