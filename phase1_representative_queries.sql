-- Phase I representative SQL queries for personalized recommendations
-- MySQL 8.0+

USE yelp_project;

-- Replace these values before running the queries.
SET @target_user_id = 'REPLACE_WITH_A_USER_ID';
SET @selected_city = 'Philadelphia';
SET @selected_category = 'Restaurants';

-- Query 1
-- What businesses has a selected user previously reviewed, and what ratings did the user assign?
SELECT
    r.business_id,
    b.name AS business_name,
    b.city,
    r.stars AS user_rating,
    r.`date` AS review_date
FROM review AS r
JOIN business AS b
    ON b.business_id = r.business_id
WHERE r.user_id = @target_user_id
ORDER BY r.`date` DESC;

-- Query 2
-- Which users have the most similar rating patterns to the selected user?
-- Cosine similarity is calculated over businesses reviewed by both users.
WITH target_ratings AS (
    SELECT business_id, stars AS target_stars
    FROM review
    WHERE user_id = @target_user_id
),
shared_ratings AS (
    SELECT
        r.user_id AS similar_user_id,
        r.business_id,
        r.stars AS similar_user_stars,
        t.target_stars
    FROM review AS r
    JOIN target_ratings AS t
        ON t.business_id = r.business_id
    WHERE r.user_id <> @target_user_id
),
user_similarity AS (
    SELECT
        similar_user_id,
        COUNT(*) AS common_business_count,
        SUM(similar_user_stars * target_stars) /
            NULLIF(
                SQRT(SUM(similar_user_stars * similar_user_stars)) *
                SQRT(SUM(target_stars * target_stars)),
                0
            ) AS cosine_similarity
    FROM shared_ratings
    GROUP BY similar_user_id
)
SELECT
    u.user_id,
    u.name,
    s.common_business_count,
    ROUND(s.cosine_similarity, 4) AS cosine_similarity
FROM user_similarity AS s
JOIN `user` AS u
    ON u.user_id = s.similar_user_id
WHERE s.common_business_count >= 3
  AND s.cosine_similarity > 0
ORDER BY s.cosine_similarity DESC, s.common_business_count DESC
LIMIT 20;

-- Query 3
-- What are the Top 10 unreviewed businesses predicted for the selected user?
WITH target_ratings AS (
    SELECT business_id, stars AS target_stars
    FROM review
    WHERE user_id = @target_user_id
),
shared_ratings AS (
    SELECT
        r.user_id AS similar_user_id,
        r.business_id,
        r.stars AS similar_user_stars,
        t.target_stars
    FROM review AS r
    JOIN target_ratings AS t
        ON t.business_id = r.business_id
    WHERE r.user_id <> @target_user_id
),
user_similarity AS (
    SELECT
        similar_user_id,
        COUNT(*) AS common_business_count,
        SUM(similar_user_stars * target_stars) /
            NULLIF(
                SQRT(SUM(similar_user_stars * similar_user_stars)) *
                SQRT(SUM(target_stars * target_stars)),
                0
            ) AS cosine_similarity
    FROM shared_ratings
    GROUP BY similar_user_id
    HAVING COUNT(*) >= 3
),
candidate_scores AS (
    SELECT
        r.business_id,
        COUNT(DISTINCT s.similar_user_id) AS supporting_user_count,
        SUM(s.cosine_similarity * r.stars) /
            NULLIF(SUM(s.cosine_similarity), 0) AS predicted_rating
    FROM user_similarity AS s
    JOIN review AS r
        ON r.user_id = s.similar_user_id
    WHERE s.cosine_similarity > 0
      AND NOT EXISTS (
          SELECT 1
          FROM review AS existing_review
          WHERE existing_review.user_id = @target_user_id
            AND existing_review.business_id = r.business_id
      )
    GROUP BY r.business_id
)
SELECT
    b.business_id,
    b.name AS business_name,
    b.city,
    b.stars AS Yelp_average_rating,
    ROUND(c.predicted_rating, 2) AS predicted_rating,
    c.supporting_user_count
FROM candidate_scores AS c
JOIN business AS b
    ON b.business_id = c.business_id
WHERE c.supporting_user_count >= 2
ORDER BY c.predicted_rating DESC, c.supporting_user_count DESC
LIMIT 10;

-- Query 4
-- How does the Top 10 list change when it is restricted to a city and business category?
WITH target_ratings AS (
    SELECT business_id, stars AS target_stars
    FROM review
    WHERE user_id = @target_user_id
),
shared_ratings AS (
    SELECT
        r.user_id AS similar_user_id,
        r.business_id,
        r.stars AS similar_user_stars,
        t.target_stars
    FROM review AS r
    JOIN target_ratings AS t
        ON t.business_id = r.business_id
    WHERE r.user_id <> @target_user_id
),
user_similarity AS (
    SELECT
        similar_user_id,
        COUNT(*) AS common_business_count,
        SUM(similar_user_stars * target_stars) /
            NULLIF(
                SQRT(SUM(similar_user_stars * similar_user_stars)) *
                SQRT(SUM(target_stars * target_stars)),
                0
            ) AS cosine_similarity
    FROM shared_ratings
    GROUP BY similar_user_id
    HAVING COUNT(*) >= 3
),
candidate_scores AS (
    SELECT
        r.business_id,
        COUNT(DISTINCT s.similar_user_id) AS supporting_user_count,
        SUM(s.cosine_similarity * r.stars) /
            NULLIF(SUM(s.cosine_similarity), 0) AS predicted_rating
    FROM user_similarity AS s
    JOIN review AS r
        ON r.user_id = s.similar_user_id
    WHERE s.cosine_similarity > 0
      AND NOT EXISTS (
          SELECT 1
          FROM review AS existing_review
          WHERE existing_review.user_id = @target_user_id
            AND existing_review.business_id = r.business_id
      )
    GROUP BY r.business_id
)
SELECT
    b.business_id,
    b.name AS business_name,
    b.city,
    bc.category,
    ROUND(c.predicted_rating, 2) AS predicted_rating,
    c.supporting_user_count
FROM candidate_scores AS c
JOIN business AS b
    ON b.business_id = c.business_id
JOIN business_category AS bc
    ON bc.business_id = b.business_id
WHERE b.city = @selected_city
  AND bc.category = @selected_category
  AND c.supporting_user_count >= 2
ORDER BY c.predicted_rating DESC, c.supporting_user_count DESC
LIMIT 10;


-- Query 5
-- Which businesses perform best in their markets, and where are potential business opportunities?

USE yelp_project;

WITH business_stats AS (
    SELECT
        b.business_id,
        b.name AS business_name,
        b.city,
        bc.category,
        AVG(r.stars) AS avg_rating,
        COUNT(*) AS review_count
    FROM business b
    JOIN review r
        ON b.business_id = r.business_id
    JOIN business_category bc
        ON b.business_id = bc.business_id
    GROUP BY
        b.business_id, b.name,
        b.city, bc.category
    HAVING COUNT(*) >= 20
),
market_stats AS (
    SELECT
        city,
        category,
        AVG(avg_rating) AS market_avg_rating,
        AVG(review_count) AS market_avg_reviews,
        SUM(review_count) AS market_total_reviews
    FROM business_stats
    GROUP BY city, category
),
market_benchmarks AS (
    SELECT
        *,
        AVG(market_total_reviews) OVER ()
            AS overall_market_activity,
        AVG(market_avg_rating) OVER ()
            AS overall_market_rating
    FROM market_stats
),
ranked_businesses AS (
    SELECT
        bs.*,
        mb.market_avg_rating,
        mb.market_avg_reviews,
        mb.market_total_reviews,
        mb.overall_market_activity,
        mb.overall_market_rating,
        PERCENT_RANK() OVER (
            PARTITION BY bs.city, bs.category
            ORDER BY
                bs.avg_rating DESC,
                bs.review_count DESC
        ) AS performance_rank
    FROM business_stats bs
    JOIN market_benchmarks mb
        ON bs.city = mb.city
       AND bs.category = mb.category
)
SELECT
    business_id,
    business_name,
    city,
    category,
    ROUND(avg_rating, 2) AS avg_rating,
    review_count,
    ROUND(performance_rank, 4) AS percentile_rank,

    CASE
        WHEN performance_rank <= 0.10
        THEN 1 ELSE 0
    END AS top_10_percent,

    CASE
        WHEN market_total_reviews > overall_market_activity
         AND market_avg_rating < overall_market_rating
        THEN 1 ELSE 0
    END AS market_opportunity,

    CASE
        WHEN avg_rating > market_avg_rating
         AND review_count < market_avg_reviews
        THEN 1 ELSE 0
    END AS underrecognized_business

FROM ranked_businesses
ORDER BY
    city, category, performance_rank;



-- Query 6
-- Which businesses have the highest proportions of negative reviews, and how do their ratings change over time?

USE yelp_project;

WITH negative_stats AS (
    SELECT
        b.business_id,
        b.name AS business_name,
        bc.category,
        COUNT(*) AS total_reviews,
        SUM(
            CASE
                WHEN r.stars <= 2 THEN 1
                ELSE 0
            END
        ) AS negative_reviews
    FROM business b
    JOIN review r
        ON b.business_id = r.business_id
    JOIN business_category bc
        ON b.business_id = bc.business_id
    GROUP BY
        b.business_id, b.name, bc.category
    HAVING COUNT(*) >= 20
),
negative_ranked AS (
    SELECT
        *,
        negative_reviews * 1.0 /
            total_reviews AS negative_ratio,
        RANK() OVER (
            PARTITION BY category
            ORDER BY
                negative_reviews * 1.0 /
                total_reviews DESC
        ) AS negative_rank
    FROM negative_stats
),
yearly_ratings AS (
    SELECT
        business_id,
        YEAR(`date`) AS review_year,
        AVG(stars) AS yearly_avg_rating,
        COUNT(*) AS yearly_review_count
    FROM review
    WHERE `date` IS NOT NULL
    GROUP BY
        business_id,
        YEAR(`date`)
),
rating_trends AS (
    SELECT
        *,
        LAG(yearly_avg_rating) OVER (
            PARTITION BY business_id
            ORDER BY review_year
        ) AS previous_avg_rating
    FROM yearly_ratings
)
SELECT
    n.business_id,
    n.business_name,
    n.category,
    n.total_reviews,
    ROUND(n.negative_ratio * 100, 2)
        AS negative_percentage,
    n.negative_rank,
    t.review_year,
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
JOIN rating_trends t
    ON n.business_id = t.business_id
ORDER BY
    n.category,
    n.negative_rank,
    n.business_id,
    t.review_year;



-- Query 7
-- How do business ratings and review volumes vary across cities, categories, and years?

USE yelp_project;

WITH yearly_reviews AS (
    SELECT
        b.city,
        bc.category,
        YEAR(r.`date`) AS review_year,
        r.stars
    FROM business b
    JOIN review r
        ON b.business_id = r.business_id
    JOIN business_category bc
        ON b.business_id = bc.business_id
    WHERE r.`date` IS NOT NULL
)
SELECT
    city,
    category,

    CASE
        WHEN GROUPING(review_year) = 1
        THEN 'All Years'
        ELSE CAST(review_year AS CHAR)
    END AS review_year,

    ROUND(AVG(stars), 2) AS avg_rating,
    COUNT(*) AS review_count

FROM yearly_reviews
GROUP BY
    city, category, review_year WITH ROLLUP

HAVING GROUPING(city) = 0
   AND GROUPING(category) = 0

ORDER BY
    city,
    category,
    GROUPING(review_year),
    review_year;



-- Query 8
-- What is the overall quality score of each business based on ratings, review counts, and rating consistency?

USE yelp_project;

WITH business_stats AS (
    SELECT
        b.business_id,
        AVG(r.stars) AS avg_rating,
        COUNT(*) AS review_count,
        STDDEV_POP(r.stars) AS rating_stddev
    FROM business b
    JOIN review r
        ON b.business_id = r.business_id
    GROUP BY b.business_id
    HAVING COUNT(*) >= 20
),
normalized_scores AS (
    SELECT
        business_id,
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
    business_id,
    ROUND(avg_rating, 2) AS avg_rating,
    review_count,
    ROUND(rating_stddev, 2) AS rating_stddev,

    ROUND(
        0.6 * rating_score +
        0.2 * volume_score +
        0.2 * consistency_score,
        4
    ) AS quality_score

FROM normalized_scores
ORDER BY quality_score DESC;



