-- Q7. Roll up individual reviews after joining both dimensions.
WITH markets AS (
    SELECT UPPER(b.city) AS city, bc.category, YEAR(r.date) AS yr, r.stars AS points, 1 AS n
    FROM review r IGNORE INDEX (idx_review_business_date)
    JOIN business b USING (business_id)
    JOIN business_category bc USING (business_id)
    WHERE r.date IS NOT NULL AND b.city = 'Philadelphia' AND bc.category IN ('Restaurants', 'Food')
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
