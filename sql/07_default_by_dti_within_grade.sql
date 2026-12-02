-- 7. Same idea as query 6, but inside each grade. Riskier grades may simply
-- have higher dti, so this checks whether dti still matters among borrowers
-- that Lending Club gave the same grade.
-- One row per grade and dti bucket. The loans column shows how many loans each
-- percent is based on. A percent from a few hundred loans is less certain.
WITH b AS (
    SELECT
        grade,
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
    grade,
    dti_bucket,
    COUNT(*)                                  AS loans,
    SUM(is_bad)                               AS bad_loans,
    ROUND(100.0 * SUM(is_bad) / COUNT(*), 2)  AS default_pct
FROM b
GROUP BY grade, dti_bucket
ORDER BY grade, dti_bucket;
