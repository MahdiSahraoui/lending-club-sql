-- 5. Data quality checks. Each SELECT counts rows that fail one rule.
-- UNION ALL stacks the results into one report: check name, rows flagged.
SELECT 'missing int_rate' AS check_name, COUNT(*) AS rows_flagged FROM loans WHERE int_rate IS NULL
UNION ALL SELECT 'missing grade',             COUNT(*) FROM loans WHERE grade IS NULL
UNION ALL SELECT 'missing loan_status',       COUNT(*) FROM loans WHERE loan_status IS NULL
UNION ALL SELECT 'missing annual_inc',        COUNT(*) FROM loans WHERE annual_inc IS NULL
UNION ALL SELECT 'missing dti',               COUNT(*) FROM loans WHERE dti IS NULL
UNION ALL SELECT 'missing emp_length',        COUNT(*) FROM loans WHERE emp_length IS NULL
UNION ALL SELECT 'duplicate id (extra rows)', COUNT(*) - COUNT(DISTINCT id) FROM loans
UNION ALL SELECT 'int_rate > 40 or <= 0',     COUNT(*) FROM loans WHERE int_rate > 40 OR int_rate <= 0
UNION ALL SELECT 'dti < 0 or > 100',          COUNT(*) FROM loans WHERE dti < 0 OR dti > 100
UNION ALL SELECT 'annual_inc = 0',            COUNT(*) FROM loans WHERE annual_inc = 0
UNION ALL SELECT 'loan_amnt outside 1K-40K',  COUNT(*) FROM loans WHERE loan_amnt < 1000 OR loan_amnt > 40000
UNION ALL SELECT 'grade not A-G',             COUNT(*) FROM loans WHERE grade NOT IN ('A','B','C','D','E','F','G')
UNION ALL SELECT 'issue_month not in 2015',   COUNT(*) FROM loans WHERE issue_month NOT LIKE '2015-%';
