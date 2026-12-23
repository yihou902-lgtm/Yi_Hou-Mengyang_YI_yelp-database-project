-- Join profiles before computing per-business aggregates.
-- Which businesses perform best in their markets, and where are potential business opportunities?

WITH ratings AS (
    SELECT b.business_id, b.name AS business_name, b.city, AVG(r.stars) AS avg_rating, COUNT(*) AS review_count
    FROM review r IGNORE INDEX (idx_review_business_date)
    JOIN business b USING (business_id)
    WHERE b.city IS NOT NULL
    GROUP BY b.business_id, b.name, b.city
    HAVING COUNT(*) >= 20
),
business_stats AS (
    SELECT r.business_id, r.business_name, r.city, bc.category,
           r.avg_rating, r.review_count
    FROM ratings r
    JOIN business_category bc USING (business_id)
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
    market_total_reviews,
    ROUND(market_avg_rating, 2) AS market_avg_rating,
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
-- Prioritize local leaders across markets before breaking ties by activity.
WHERE market_total_reviews >= 1000
ORDER BY market_opportunity DESC, top_10_percent DESC, underrecognized_business DESC,
         performance_rank, market_total_reviews DESC, city, category, business_id
LIMIT 100;
