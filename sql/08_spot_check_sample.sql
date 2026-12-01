-- 8. Ten loans picked in a fixed, repeatable way (same ten every run),
-- for checking by hand against the raw CSV.
SELECT id, issue_d, loan_amnt, term_months, int_rate, grade, loan_status, annual_inc, dti
FROM loans
ORDER BY (CAST(id AS INTEGER) * 7919) % 100003
LIMIT 10;
