-- 3. Vintage (cohort) analysis: default rate by the month the loan started,
-- split by term. A "vintage" is the group of loans issued in the same month.
-- pct_current shows how many are still being paid. Loans from late 2015
-- have had less time to go bad, so their default rate can look lower.
WITH flags AS (
    SELECT
        issue_month,
        term_months,
        CASE WHEN loan_status IN ('Charged Off', 'Default') THEN 1 ELSE 0 END AS is_bad,
        CASE WHEN loan_status IN ('Fully Paid', 'Charged Off', 'Default') THEN 1 ELSE 0 END AS is_finished,
        CASE WHEN loan_status = 'Current' THEN 1 ELSE 0 END AS is_current
    FROM loans
)
SELECT
    issue_month,
    term_months,
    COUNT(*)                                          AS loans,
    ROUND(100.0 * SUM(is_bad) / COUNT(*), 2)          AS default_pct,
    ROUND(100.0 * SUM(is_bad) / SUM(is_finished), 2)  AS default_pct_fin,
    ROUND(100.0 * SUM(is_current) / COUNT(*), 2)      AS pct_current
FROM flags
GROUP BY issue_month, term_months
ORDER BY issue_month, term_months;
