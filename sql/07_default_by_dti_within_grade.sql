-- 7. Same idea as query 6, but inside each grade. Riskier grades may simply
-- have higher dti, so this checks whether dti still matters among borrowers
-- that Lending Club gave the same grade.
-- In SQLite, (dti_bucket = '1) 0-10') is 1 when true and 0 when false,
-- so SUM of it counts the loans in that bucket.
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
    ROUND(100.0 * SUM(CASE WHEN dti_bucket = '1) 0-10'  THEN is_bad END) / SUM(dti_bucket = '1) 0-10'),  2) AS dti_0_10,
    ROUND(100.0 * SUM(CASE WHEN dti_bucket = '2) 10-20' THEN is_bad END) / SUM(dti_bucket = '2) 10-20'), 2) AS dti_10_20,
    ROUND(100.0 * SUM(CASE WHEN dti_bucket = '3) 20-30' THEN is_bad END) / SUM(dti_bucket = '3) 20-30'), 2) AS dti_20_30,
    ROUND(100.0 * SUM(CASE WHEN dti_bucket = '4) 30+'   THEN is_bad END) / SUM(dti_bucket = '4) 30+'),   2) AS dti_30_plus
FROM b
GROUP BY grade
ORDER BY grade;
