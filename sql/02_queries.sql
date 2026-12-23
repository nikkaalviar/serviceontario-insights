-- Q1. Data Check: months and date range per line of business
SELECT DISTINCT line_of_business, 
    COUNT(*) AS months, 
    MIN(month) AS first_month, 
    MAX(month) AS last_month
FROM contact_centre
GROUP BY line_of_business
ORDER BY months;

-- Q2. Call weighted average wait by line and year
SELECT DISTINCT line_of_business,
    year AS year,
    SUM(calls) AS calls,
    ROUND(SUM(calls * avg_wait_min) / NULLIF(SUM(calls), 0), 2) AS weighted_wait_min
FROM contact_centre
GROUP BY line_of_business, year
ORDER BY line_of_business, year;

-- Q3. Rank lines by weighted wait over the whole period
SELECT DISTINCT line_of_business,
    SUM(calls) AS calls,
    ROUND(SUM(calls * avg_wait_min) / NULLIF(SUM(calls), 0), 2) AS weighted_wait_min,
    Rank() OVER (ORDER BY SUM(calls * avg_wait_min) / NULLIF(SUM(calls), 0) DESC) AS wait_rank
FROM contact_centre
WHERE avg_wait_min IS NOT NULL
GROUP BY line_of_business, year;

-- Q4. Ten worst months
SELECT line_of_business, month, calls, avg_wait_min
FROM contact_centre
WHERE avg_wait_min IS NOT NULL
GROUP BY line_of_business, month, calls, avg_wait_min
ORDER BY avg_wait_min DESC;

-- Q5. Share of total calls in percentage by line
SELECT line_of_business,
    SUM(calls) AS calls,
    ROUND(100.0 * SUM(calls) / SUM(SUM(calls)) OVER (), 1) AS total_calls_percentage
FROM contact_centre
GROUP BY line_of_business
ORDER BY calls DESC;