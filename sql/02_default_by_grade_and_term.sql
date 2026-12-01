-- 2. Default rate by grade (A to G), split by loan term (36 vs 60 months).
-- "Bad" loan = Charged Off or Default.
-- default_pct     = bad loans / all loans
-- default_pct_fin = bad loans / finished loans only (Fully Paid, Charged Off, Default).
--   The data stops at the end of 2018, so many 60-month loans are still running.
--   The second rate compares only loans whose story is over.
WITH flags AS (
    SELECT
        grade,
        term_months,
        CASE WHEN loan_status IN ('Charged Off', 'Default') THEN 1 ELSE 0 END AS is_bad,
        CASE WHEN loan_status IN ('Fully Paid', 'Charged Off', 'Default') THEN 1 ELSE 0 END AS is_finished
    FROM loans
)
SELECT
    grade,
    term_months,
    COUNT(*)                                          AS loans,
    SUM(is_bad)                                       AS bad_loans,
    ROUND(100.0 * SUM(is_bad) / COUNT(*), 2)          AS default_pct,
    ROUND(100.0 * SUM(is_bad) / SUM(is_finished), 2)  AS default_pct_fin,
    ROUND(100.0 * SUM(is_finished) / COUNT(*), 2)     AS pct_finished
FROM flags
GROUP BY grade, term_months
ORDER BY grade, term_months;
