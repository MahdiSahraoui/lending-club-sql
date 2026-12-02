-- 8. Ten loans picked in a fixed, repeatable way (same ten every run),
-- for checking by hand against the raw CSV.
-- issue_d is the raw date ("Jul-2015"), issue_month is the cleaned one ("2015-07").
-- The ORDER BY mixes up the ids (multiply by one number, keep the remainder
-- after dividing by another), so the 10 loans come from across the whole year
-- instead of just the lowest ids.
SELECT id, issue_d, issue_month, loan_amnt, term_months, int_rate, grade, loan_status, annual_inc, dti
FROM loans
ORDER BY (CAST(id AS INTEGER) * 7919) % 100003
LIMIT 10;
