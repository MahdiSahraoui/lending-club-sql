-- 4. Late-payment buckets by grade.
-- CASE WHEN inside SUM counts only the rows that match, so one pass over
-- the table gives both buckets side by side.
SELECT
    grade,
    COUNT(*) AS loans,
    SUM(CASE WHEN loan_status = 'Late (16-30 days)'  THEN 1 ELSE 0 END) AS late_16_30,
    SUM(CASE WHEN loan_status = 'Late (31-120 days)' THEN 1 ELSE 0 END) AS late_31_120,
    ROUND(100.0 * SUM(CASE WHEN loan_status = 'Late (16-30 days)'  THEN 1 ELSE 0 END) / COUNT(*), 3) AS pct_16_30,
    ROUND(100.0 * SUM(CASE WHEN loan_status = 'Late (31-120 days)' THEN 1 ELSE 0 END) / COUNT(*), 3) AS pct_31_120
FROM loans
GROUP BY grade
ORDER BY grade;
