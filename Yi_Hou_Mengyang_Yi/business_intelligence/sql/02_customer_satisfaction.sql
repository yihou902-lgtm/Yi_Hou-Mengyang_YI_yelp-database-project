-- Which businesses have the highest proportions of negative reviews, and how do their ratings change over time?

WITH annual AS (
    SELECT business_id, YEAR(`date`) AS review_year,
           COUNT(*) AS yearly_review_count, AVG(stars) AS yearly_avg_rating,
           SUM(stars <= 2) AS negatives
    FROM review IGNORE INDEX (idx_review_business_date)
    GROUP BY business_id, YEAR(`date`)
),
totals AS (
    SELECT business_id, SUM(yearly_review_count) AS total_reviews,
           CAST(SUM(negatives) AS DECIMAL(24,12)) / SUM(yearly_review_count) AS negative_ratio
    FROM annual
    GROUP BY business_id
    HAVING SUM(yearly_review_count) >= 20
),
negative_ranked AS (
    SELECT t.*, bc.category,
           RANK() OVER (PARTITION BY bc.category ORDER BY t.negative_ratio DESC) AS negative_rank
    FROM totals t
    JOIN business_category bc USING (business_id)
    WHERE bc.category = 'Restaurants'
),
rating_trends AS (
    SELECT business_id, review_year, yearly_review_count, yearly_avg_rating,
           LAG(review_year) OVER w AS previous_year,
           LAG(yearly_avg_rating) OVER w AS previous_avg_rating
    FROM annual
    WHERE review_year IS NOT NULL
    WINDOW w AS (PARTITION BY business_id ORDER BY review_year)
)
SELECT
    n.business_id,
    b.name AS business_name,
    n.category,
    n.total_reviews,
    ROUND(n.negative_ratio * 100, 2)
        AS negative_percentage,
    n.negative_rank,
    t.review_year,
    t.previous_year,
    t.yearly_review_count,
    ROUND(t.yearly_avg_rating, 2)
        AS yearly_avg_rating,
    ROUND(t.previous_avg_rating, 2)
        AS previous_avg_rating,
    ROUND(
        t.yearly_avg_rating -
        t.previous_avg_rating, 2
    ) AS rating_change,

    CASE
        WHEN t.yearly_avg_rating <
             t.previous_avg_rating
        THEN 1 ELSE 0
    END AS declining_rating

FROM negative_ranked n
JOIN business b ON b.business_id = n.business_id
JOIN rating_trends t
    ON n.business_id = t.business_id
WHERE n.negative_rank <= 10
ORDER BY
    n.category,
    n.negative_rank,
    n.business_id,
    t.review_year
LIMIT 500;
