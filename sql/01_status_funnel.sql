-- 1. Funnel: how many 2015 loans are in each status, as a count and a percent.
-- SUM(COUNT(*)) OVER () is a window function: it adds up the counts of
-- every group, giving the grand total on each row, so we can divide by it.
SELECT
    loan_status,
    COUNT(*) AS loans,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct_of_all
FROM loans
GROUP BY loan_status
ORDER BY loans DESC;
