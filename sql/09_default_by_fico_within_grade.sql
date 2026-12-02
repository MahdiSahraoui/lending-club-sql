-- 9. Does the FICO credit score still predict default inside the same grade?
-- A higher FICO score means a better credit history. The lowest score in this
-- data is 660. fico_range_low is the bottom of the score range in the raw file.
-- Same method as query 7, with the number of loans behind each percent.
WITH b AS (
    SELECT
        grade,
        CASE
            WHEN fico_range_low < 680 THEN '1) 660-679'
            WHEN fico_range_low < 700 THEN '2) 680-699'
            WHEN fico_range_low < 740 THEN '3) 700-739'
            ELSE                           '4) 740+'
        END AS fico_bucket,
        CASE WHEN loan_status IN ('Charged Off', 'Default') THEN 1 ELSE 0 END AS is_bad
    FROM loans
    WHERE fico_range_low IS NOT NULL
)
SELECT
    grade,
    fico_bucket,
    COUNT(*)                                  AS loans,
    SUM(is_bad)                               AS bad_loans,
    ROUND(100.0 * SUM(is_bad) / COUNT(*), 2)  AS default_pct
FROM b
GROUP BY grade, fico_bucket
ORDER BY grade, fico_bucket;
