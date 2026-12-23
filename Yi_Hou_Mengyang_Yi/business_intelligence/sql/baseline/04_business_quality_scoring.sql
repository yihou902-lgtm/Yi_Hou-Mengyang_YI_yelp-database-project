-- Reference plan for the same report slice.
-- What is the overall quality score of each business based on ratings, review counts, and rating consistency?

WITH business_stats AS (
    SELECT
        r.business_id, b.name AS business_name, b.city,
        AVG(r.stars) AS avg_rating,
        COUNT(*) AS review_count,
        STDDEV_POP(r.stars) AS rating_stddev
    FROM review r IGNORE INDEX (idx_review_business_date)
    JOIN business b USING (business_id)
    GROUP BY r.business_id, b.name, b.city
    HAVING COUNT(*) >= 20
),
normalized_scores AS (
    SELECT
        business_id, business_name, city,
        avg_rating,
        review_count,
        rating_stddev,

        (avg_rating - 1) / 4
            AS rating_score,

        LOG(1 + review_count) /
        NULLIF(
            MAX(LOG(1 + review_count)) OVER (),
            0
        ) AS volume_score,

        1 - rating_stddev / 2
            AS consistency_score

    FROM business_stats
)
SELECT
    s.business_id, business_name, city,
    ROUND(avg_rating, 2) AS avg_rating,
    s.review_count,
    ROUND(rating_stddev, 2) AS rating_stddev,

    ROUND(
        0.6 * rating_score +
        0.2 * volume_score +
        0.2 * consistency_score,
        4
    ) AS quality_score

FROM normalized_scores s
ORDER BY quality_score DESC, s.business_id
LIMIT 100;
