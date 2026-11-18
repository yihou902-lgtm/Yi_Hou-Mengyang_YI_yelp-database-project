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
