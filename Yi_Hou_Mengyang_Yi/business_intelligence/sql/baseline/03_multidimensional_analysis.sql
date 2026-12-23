-- Reference plan with an extra business-year aggregation.
-- Q7. Weight annual aggregates by review count, including the all-years subtotal.
WITH annual AS (
    SELECT business_id, UPPER(b.city) AS city, YEAR(`date`) AS yr, SUM(review.stars) AS points, COUNT(*) AS n
    FROM review IGNORE INDEX (idx_review_business_date)
    JOIN business b USING (business_id)
    WHERE b.city = 'Philadelphia' AND `date` IS NOT NULL
    GROUP BY business_id, UPPER(b.city), YEAR(`date`)
),
markets AS (
    SELECT a.city, bc.category, a.yr, a.points, a.n
    FROM annual a
    JOIN business_category bc USING (business_id)
    WHERE bc.category IN ('Restaurants', 'Food')
)
SELECT city, category,
       IF(GROUPING(yr), 'All Years', CAST(yr AS CHAR)) AS review_year,
       ROUND(SUM(points) / SUM(n), 2) AS avg_rating,
       SUM(n) AS review_count
FROM markets
GROUP BY city, category, yr WITH ROLLUP
HAVING GROUPING(city) = 0 AND GROUPING(category) = 0
ORDER BY city, category, GROUPING(yr), yr
LIMIT 200;
