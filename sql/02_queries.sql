-- Q1. Data Check: months and date range per line of business
SELECT line_of_business, COUNT(*) AS months, MIN(month) AS first_month, MAX(month) AS last_month
FROM contact_centre
GROUP BY line_of_business
ORDER BY months;

