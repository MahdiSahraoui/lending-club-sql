-- 6. Insight: does default rise with debt-to-income (dti)?
-- dti = monthly debt payments / monthly income, in percent.
-- CASE puts each loan into a bucket. Rows with impossible dti values are left out.
WITH b AS (
    SELECT
        CASE
            WHEN dti < 10 THEN '1) 0-10'
            WHEN dti < 20 THEN '2) 10-20'
            WHEN dti < 30 THEN '3) 20-30'
            ELSE               '4) 30+'
        END AS dti_bucket,
        CASE WHEN loan_status IN ('Charged Off', 'Default') THEN 1 ELSE 0 END AS is_bad
    FROM loans
    WHERE dti IS NOT NULL AND dti >= 0 AND dti <= 100
)
SELECT
    dti_bucket,
    COUNT(*)                                  AS loans,
    ROUND(100.0 * SUM(is_bad) / COUNT(*), 2)  AS default_pct
FROM b
GROUP BY dti_bucket
ORDER BY dti_bucket;
