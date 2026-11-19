# FINAL PROJECT PHASE I

## 1. Team Members

Yi Hou and Mengyang Yi

## 2. Target Domain
 
This project develops a Yelp-based database system that integrates personalized business recommendations and business intelligence analysis using the Yelp Academic Dataset. The system aims to help users discover suitable businesses while providing insights into business performance, customer satisfaction, and market trends.

## 3. Personalized Recommendation Questions

1. What businesses has a selected user previously reviewed, and what ratings did the user assign to them?

2. Which users have the most similar rating patterns to a selected user based on businesses they have both reviewed?

3. How many businesses have each similar user and the selected user both reviewed?

4. Which businesses have been highly rated by users most similar to the selected user but have not yet been reviewed by the selected user?

5. What predicted rating should be assigned to each unreviewed candidate business for a selected user using collaborative filtering?

6. What are the top 10 businesses that should be recommended to a selected user, excluding businesses the user has already reviewed?

7. For each recommended business, which similar users and historical ratings contributed most to its recommendation score?

8. How does the Top 10 recommendation list change when recommendations are restricted to a selected city or business category?

9. Which businesses rank among the top 10% in their city and category based on average ratings and review counts?

10. Which city–category combinations have high review activity but below-average customer ratings?

11. Which businesses have the highest proportions of negative reviews compared with other businesses in the same category?

12. Which businesses show a declining trend in average customer ratings over time?

13. How do business ratings and review volumes vary across different cities, categories, and years?

14. How can average ratings, review counts, and rating consistency be combined to calculate a business quality score?

15. Which businesses have high customer ratings but relatively low review activity compared with competitors in the same city and category?

## 4. Relational Data Model and Preliminary SQL Implementation
### 4.1 Database Design Overview
Our project, Yelp Business Intelligence and Personalized Recommendation System, uses MySQL 8.0 to implement a relational database based on the Yelp Open Dataset.

The database is designed to support two primary functions:
1. Business Intelligence: Analyzing business performance, customer satisfaction, rating trends, market opportunities, and business quality across different locations and categories.
2. Personalized Recommendation: Analyzing user preferences, review histories, social relationships, and business characteristics to generate personalized recommendations.
The relational schema consists of eight tables: business, user, review, business_category, user_friend, checkin, review_sentiment, and recommendation.

The database separates core Yelp records, multi-valued relationships, and derived analytical results to support efficient querying and data integrity.
### 4.2 Relational Schema
The eight relational tables are described below.

<img width="1506" height="1066" alt="image" src="https://github.com/user-attachments/assets/e977e4c0-662d-4f7e-ae5b-dee233c2cbcc" />

### 4.3 Primary Keys and Foreign Keys
Primary keys uniquely identify records, while foreign keys establish relationships between tables and maintain referential integrity.

<img width="1482" height="790" alt="image" src="https://github.com/user-attachments/assets/0a7d8d72-7e43-4cf6-bc7f-ed01d62e85e7" />

### 4.4 Relationship Design
The database establishes the following relationships:
1. User–Review (1:N): One user can write multiple reviews, but each review belongs to one user.
2. Business–Review (1:N): One business can receive multiple reviews, but each review refers to one business.
3. Business–Category (1:N): One business can be associated with multiple category records.
4. User–Friend (M:N): Users can have multiple friends, represented through the user_friend relationship table.
5. Business–Checkin (1:0..1): Each business can have at most one check-in record.
6. Review–Sentiment (1:0..1): Each review can have at most one associated sentiment analysis record.
7. User–Recommendation (1:N): One user can receive multiple recommendations.
8. Business–Recommendation (1:N): One business can appear in recommendations for multiple users.
These relationships allow the system to combine user behavior, business characteristics, review information, social connections, and analytical results.

### 4.5 Data Integrity Constraints

The database ensures data integrity through primary keys, foreign keys, NOT NULL, CHECK, and UNIQUE constraints.

Primary keys uniquely identify records, while foreign keys maintain relationships between tables. CHECK constraints validate review ratings (1–5), sentiment scores (−1 to 1), and recommendation scores (0–1). UNIQUE constraints prevent duplicate recommendations, and cascading operations maintain consistency when related records are updated or deleted.

### 4.6 Indexing Strategy

Indexes are created on frequently queried attributes, including business locations, ratings, review dates, categories, user friendships, and recommendation rankings.

These indexes improve the efficiency of joins, filtering, and analytical queries on large Yelp datasets.

### 4.7 Preliminary SQL Implementation

The database is implemented in MySQL 8.0 using SQL DDL statements. The following CREATE TABLE statements define the attributes, data types, primary keys, foreign keys, and constraints for all eight tables.

### 4.8 SQL DDL — Complete Table Definitions


```sql
CREATE TABLE business (
    business_id VARCHAR(32) NOT NULL,
    ...
);
```

### 4.9 Entity–Relationship Diagram

<img width="1580" height="1042" alt="image" src="https://github.com/user-attachments/assets/f4ade44b-aac2-4cc8-bcb4-a22d5ab9a546" />


## (5) Representative SQL Queries

This section presents eight representative SQL queries designed to support two main components of our Yelp Business Intelligence and Personalized Recommendation System: personalized recommendations and business intelligence analytics.

The queries demonstrate relational joins, Common Table Expressions (CTEs), window functions, advanced aggregation, and collaborative filtering using MySQL 8.0.

### 5.1 Personalized Recommendation Queries

The first four queries focus on user-based collaborative filtering. They retrieve user review histories, identify similar users, predict business ratings, and generate personalized recommendations.

**Parameters**

The following variables are used in the recommendation queries:

```sql
USE yelp_project;

SET @target_user_id = 'REPLACE_WITH_A_USER_ID';
SET @selected_city = 'Philadelphia';
SET @selected_category = 'Restaurants';
```

#### Query 1: User Review History

**Purpose:** Retrieve businesses previously reviewed by a selected user and the ratings assigned.

```sql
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
```

#### Query 2: User Similarity Analysis

**Purpose:** Identify users with similar rating patterns using cosine similarity over commonly reviewed businesses.

```sql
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
```

#### Query 3: Top 10 Personalized Recommendations

**Purpose:** Predict ratings for businesses the selected user has not reviewed and return the top 10 recommendations.

```sql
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
```

#### Query 4: Location- and Category-Based Recommendations

**Purpose:** Generate the top 10 personalized recommendations restricted to a selected city and business category.

```sql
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
```

### 5.2 Business Intelligence Analytics Queries

The following four queries focus on business performance, market opportunities, customer satisfaction, multidimensional analysis, and business quality evaluation.

#### Query 5: Business Performance and Market Opportunity Analysis

**Purpose:** Identify top-performing businesses within each city and category, detect potential market opportunities, and discover highly rated but underrecognized businesses.

```sql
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
```

#### Query 6: Customer Satisfaction and Rating Trend Analysis

**Purpose:** Identify businesses with high proportions of negative reviews and examine changes in their average ratings over time.

```sql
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
```

#### Query 7: Multidimensional Business Analysis

**Purpose:** Compare average ratings and review volumes across cities, categories, and years using advanced aggregation.

```sql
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
```

#### Query 8: Business Quality Scoring

**Purpose:** Calculate a composite business quality score based on average ratings, review volume, and rating consistency.

```sql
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
```



## 6.Data Loading Plan

### 6.1 Data Sources

Our project uses the Yelp Open Dataset, which provides business information, user profiles, customer reviews, and check-in records. The primary data sources include:

- `yelp_academic_dataset_business.json`
- `yelp_academic_dataset_user.json`
- `yelp_academic_dataset_review.json`
- `yelp_academic_dataset_checkin.json`

### 6.2 Data Loading Process

We use Python and MySQL Connector/Python to parse the JSON files and import the data into MySQL 8.0.

The loading process includes data extraction, cleaning, type conversion, and batch insertion. Business and user records are loaded before dependent records to satisfy foreign key constraints.

### 6.3 Data Transformation

Several transformations are required to convert the original JSON data into relational tables:

- **Business Categories:** Split multi-valued categories into separate records in `business_category`.
- **User Friendships:** Extract friendship relationships from the user dataset into `user_friend`.
- **Check-in Records:** Store business check-in timestamps in the `checkin` table.
- **Data Cleaning:** Handle missing values, convert dates and numerical fields, and process special characters in review text.

### 6.4 Challenges and Solutions

The main challenges include large dataset sizes, data type inconsistencies, and foreign key dependencies.

We address these issues through batch insertion, appropriate data type selection, data preprocessing, and indexing.

The `review_sentiment` and `recommendation` tables will store derived results generated by the sentiment analysis and recommendation components.


## (7) Output / Interface

Our system will present results through SQL query outputs and a simple user interface, supporting both personalized business recommendations and business intelligence analysis.

### 7.1 Personalized Recommendation

Users will be able to select a user ID and optionally filter businesses by city and category. The system will generate a ranked list of recommended businesses based on user preferences and review history.

The recommendation results will include:

- Business name and location
- Business category
- Average star rating
- Predicted preference score
- Recommendation ranking

### 7.2 Business Intelligence Analysis

The system will also provide analytical results to evaluate business performance and identify market opportunities.

The outputs will include:

- Top-performing businesses by city and category
- Businesses with declining ratings or high negative-review ratios
- Market opportunities based on review activity and customer ratings
- Business quality rankings and rating trends over time

Results will be displayed using SQL result tables and, where feasible, simple charts for comparison and trend analysis.

### 7.3 User Interface

We plan to develop a lightweight interface that allows users to select recommendation or analysis functions, enter filtering criteria, and view the corresponding results.

The interface will retrieve data from the MySQL database and display the results in a clear, structured format.

The final system will demonstrate how relational database queries can support personalized recommendations and business decision-making.

## (8) Specializations

### Minor Specialization: Advanced SQL and Business Intelligence Analytics

Our minor specialization focuses on applying advanced SQL techniques to business intelligence analysis using the Yelp Open Dataset.

**Technical Approach**

We plan to use MySQL 8.0 to implement complex analytical queries involving multiple tables, including `business`, `review`, `business_category`, and `review_sentiment`.

The main techniques include:

- **Common Table Expressions (CTEs):** Organize complex queries and intermediate analytical results.
- **Window Functions:** Use `RANK()`, `PERCENT_RANK()`, and `LAG()` to evaluate business rankings and rating trends.
- **Advanced Aggregation:** Apply `GROUP BY`, `HAVING`, and `ROLLUP` to analyze business performance across cities, categories, and years.
- **Conditional Aggregation:** Calculate negative-review ratios and other customer satisfaction indicators.
- **Composite Scoring:** Combine average ratings, review volume, and rating consistency to evaluate business quality.

**Implementation Plan**

We will develop SQL queries to address five main analytical tasks:

1. **Business Performance Ranking:** Identify top-performing businesses within each city and category.
2. **Market Opportunity Analysis:** Discover underserved markets and highly rated but underrecognized businesses.
3. **Customer Satisfaction Analysis:** Identify businesses with high negative-review ratios or declining ratings over time.
4. **Multidimensional Business Analysis:** Compare review volumes and average ratings across cities, categories, and years.
5. **Business Quality Scoring:** Evaluate businesses using a composite score based on ratings, review volume, and consistency.

We will also evaluate query performance on the large Yelp dataset and apply indexing or query optimization where necessary.

**Expected Outcome**

This specialization will produce a collection of advanced SQL queries that provide meaningful business insights and demonstrate the analytical capabilities of relational database systems.
