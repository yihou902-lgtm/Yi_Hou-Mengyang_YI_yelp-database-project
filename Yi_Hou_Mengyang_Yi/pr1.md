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

1. **Business Intelligence:** Analyzing business performance, customer satisfaction, rating trends, market opportunities, and business quality across different locations and categories.
2. **Personalized Recommendation:** Analyzing user preferences, review histories, social relationships, and business characteristics to generate personalized recommendations.

The relational schema consists of seven tables: `business`, `user`, `review`, `business_category`, `user_friend`, `checkin`, and `recommendation`.

The database separates core Yelp records, multi-valued relationships, and derived analytical results to support efficient querying and data integrity.

### 4.2 Relational Schema

The database consists of seven relational tables, each serving a specific purpose.

| Table | Description | Primary Key |
|---|---|---|
| `business` | Stores business information, locations, ratings, categories, and operating details. | `business_id` |
| `user` | Stores user profiles, review statistics, friendship information, and user activity. | `user_id` |
| `review` | Stores customer reviews, ratings, review text, and timestamps. | `review_id` |
| `business_category` | Represents the relationship between businesses and their categories. | (`business_id`, `category`) |
| `user_friend` | Represents friendship relationships between users. | (`user_id`, `friend_id`) |
| `checkin` | Stores check-in timestamps associated with businesses. | `business_id` |
| `recommendation` | Stores personalized recommendation results and ranking information. | `recommendation_id` |

The schema supports analytical queries involving multiple entities while maintaining structured relationships between the original Yelp data and derived results.

### 4.3 Primary Keys and Foreign Keys

Each table has a primary key to uniquely identify its records. The `business_category` and `user_friend` tables use composite primary keys to represent relationships between entities.

Foreign keys connect related tables, including users, businesses, reviews, categories, friendships, and recommendations. These constraints ensure referential integrity across the database.

The main foreign key relationships are summarized below.

| Table | Foreign Key | Referenced Table |
|---|---|---|
| `review` | `user_id` | `user(user_id)` |
| `review` | `business_id` | `business(business_id)` |
| `business_category` | `business_id` | `business(business_id)` |
| `user_friend` | `user_id` | `user(user_id)` |
| `user_friend` | `friend_id` | `user(user_id)` |
| `checkin` | `business_id` | `business(business_id)` |
| `recommendation` | `user_id` | `user(user_id)` |
| `recommendation` | `business_id` | `business(business_id)` |

### 4.4 Relationship Design

The database establishes the following relationships:

1. **User–Review (1:N):** One user can write multiple reviews, but each review belongs to one user.
2. **Business–Review (1:N):** One business can receive multiple reviews, but each review refers to one business.
3. **Business–Category (1:N):** One business can be associated with multiple category records.
4. **User–Friend (M:N):** Users can have multiple friends, represented through the `user_friend` relationship table.
5. **Business–Checkin (1:0..1):** Each business can have at most one check-in record.
6. **User–Recommendation (1:N):** One user can receive multiple recommendations.
7. **Business–Recommendation (1:N):** One business can appear in recommendations for multiple users.

These relationships allow the system to combine user behavior, business characteristics, review information, social connections, and analytical results.

### 4.5 Data Integrity Constraints

The database ensures data integrity through primary keys, foreign keys, `NOT NULL`, `CHECK`, and `UNIQUE` constraints.

Primary keys uniquely identify records, while foreign keys maintain relationships between tables. Composite primary keys prevent duplicate category and friendship associations.

`CHECK` constraints validate review ratings (1–5) and recommendation scores (0–1). A `UNIQUE` constraint prevents duplicate recommendations for the same user, business, and algorithm.

Cascading operations maintain consistency for relationships where they are defined.

### 4.6 Indexing Strategy

Indexes are created on frequently queried attributes, including business locations, ratings, review dates, categories, user friendships, and recommendation rankings.

These indexes improve the efficiency of joins, filtering, and analytical queries on large Yelp datasets.

### 4.7 Preliminary SQL Implementation

The database is implemented in MySQL 8.0 using SQL Data Definition Language (DDL). The table definitions specify attributes, data types, primary keys, foreign keys, and integrity constraints.

The complete SQL schema is provided in Section 4.8.

### 4.8 SQL DDL — Complete Table Definitions

The following SQL statements define the seven tables used in our system.

The tables are created in an order that satisfies foreign key dependencies.

```sql
CREATE TABLE business (
    business_id VARCHAR(32) NOT NULL,
    name VARCHAR(255) NOT NULL,
    address VARCHAR(500),
    city VARCHAR(120),
    state VARCHAR(20),
    postal_code VARCHAR(20),
    latitude DECIMAL(10,7),
    longitude DECIMAL(10,7),
    stars DECIMAL(2,1),
    review_count INT UNSIGNED DEFAULT 0,
    is_open TINYINT(1),
    attributes JSON,
    categories TEXT,
    hours JSON,

    PRIMARY KEY (business_id),

    KEY idx_business_city_state (city, state),
    KEY idx_business_stars (stars)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
```

```sql
CREATE TABLE `user` (
    user_id VARCHAR(32) NOT NULL,
    name VARCHAR(255),
    review_count INT UNSIGNED DEFAULT 0,
    yelping_since DATETIME,
    useful INT UNSIGNED DEFAULT 0,
    funny INT UNSIGNED DEFAULT 0,
    cool INT UNSIGNED DEFAULT 0,
    elite TEXT,
    friends LONGTEXT,
    fans INT UNSIGNED DEFAULT 0,
    average_stars DECIMAL(3,2),

    compliment_hot INT UNSIGNED DEFAULT 0,
    compliment_more INT UNSIGNED DEFAULT 0,
    compliment_profile INT UNSIGNED DEFAULT 0,
    compliment_cute INT UNSIGNED DEFAULT 0,
    compliment_list INT UNSIGNED DEFAULT 0,
    compliment_note INT UNSIGNED DEFAULT 0,
    compliment_plain INT UNSIGNED DEFAULT 0,
    compliment_cool INT UNSIGNED DEFAULT 0,
    compliment_funny INT UNSIGNED DEFAULT 0,
    compliment_writer INT UNSIGNED DEFAULT 0,
    compliment_photos INT UNSIGNED DEFAULT 0,

    PRIMARY KEY (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
```

```sql
CREATE TABLE review (
    review_id VARCHAR(32) NOT NULL,
    user_id VARCHAR(32) NOT NULL,
    business_id VARCHAR(32) NOT NULL,
    stars TINYINT UNSIGNED NOT NULL,
    useful INT,
    funny INT,
    cool INT,
    text LONGTEXT,
    date DATETIME,

    PRIMARY KEY (review_id),

    KEY idx_review_user (user_id),
    KEY idx_review_business_date (business_id, date),

    CONSTRAINT fk_review_business
        FOREIGN KEY (business_id)
        REFERENCES business(business_id),

    CONSTRAINT fk_review_user
        FOREIGN KEY (user_id)
        REFERENCES `user`(user_id),

    CONSTRAINT chk_review_stars
        CHECK (stars BETWEEN 1 AND 5)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
```

```sql
CREATE TABLE business_category (
    business_id VARCHAR(32) NOT NULL,
    category VARCHAR(255) NOT NULL,

    PRIMARY KEY (business_id, category),

    KEY idx_category (category),

    CONSTRAINT fk_category_csv_staging_business
        FOREIGN KEY (business_id)
        REFERENCES business(business_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
```

```sql
CREATE TABLE user_friend (
    user_id VARCHAR(32) NOT NULL,
    friend_id VARCHAR(32) NOT NULL,

    PRIMARY KEY (user_id, friend_id),

    KEY idx_friend_id (friend_id),

    CONSTRAINT fk_user_friend_staging_user
        FOREIGN KEY (user_id)
        REFERENCES `user`(user_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,

    CONSTRAINT fk_user_friend_staging_friend
        FOREIGN KEY (friend_id)
        REFERENCES `user`(user_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
```

```sql
CREATE TABLE checkin (
    business_id VARCHAR(32) NOT NULL,
    checkin_dates LONGTEXT,

    PRIMARY KEY (business_id),

    CONSTRAINT fk_checkin_business
        FOREIGN KEY (business_id)
        REFERENCES business(business_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
```

```sql
CREATE TABLE recommendation (
    recommendation_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    user_id VARCHAR(32) NOT NULL,
    business_id VARCHAR(32) NOT NULL,
    recommendation_score FLOAT NOT NULL,
    algorithm VARCHAR(100) NOT NULL,
    rank_position INT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (recommendation_id),

    UNIQUE KEY uq_user_business_algorithm
        (user_id, business_id, algorithm),

    KEY idx_recommendation_user_rank
        (user_id, algorithm, rank_position),

    KEY idx_recommendation_business (business_id),

    CONSTRAINT fk_recommendation_business
        FOREIGN KEY (business_id)
        REFERENCES business(business_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,

    CONSTRAINT fk_recommendation_user
        FOREIGN KEY (user_id)
        REFERENCES `user`(user_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,

    CONSTRAINT chk_rank_position
        CHECK (rank_position >= 1),

    CONSTRAINT chk_recommendation_score
        CHECK (recommendation_score BETWEEN 0 AND 1)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
```

### 4.9 Entity–Relationship Diagram

The following Entity–Relationship Diagram illustrates the complete relational database structure, including all seven tables, their attributes, primary keys, foreign keys, and relationships.

The diagram uses crow's foot notation to represent relationship cardinalities.

```mermaid
erDiagram

    USER {
        varchar(32) user_id PK
        varchar(255) name
        int review_count
        datetime yelping_since
        int useful
        int funny
        int cool
        text elite
        longtext friends
        int fans
        decimal(3_2) average_stars
        int compliment_hot
        int compliment_more
        int compliment_profile
        int compliment_cute
        int compliment_list
        int compliment_note
        int compliment_plain
        int compliment_cool
        int compliment_funny
        int compliment_writer
        int compliment_photos
    }

    BUSINESS {
        varchar(32) business_id PK
        varchar(255) name
        varchar(500) address
        varchar(120) city
        varchar(20) state
        varchar(20) postal_code
        decimal(10_7) latitude
        decimal(10_7) longitude
        decimal(2_1) stars
        int review_count
        tinyint is_open
        json attributes
        text categories
        json hours
    }

    REVIEW {
        varchar(32) review_id PK
        varchar(32) user_id FK
        varchar(32) business_id FK
        tinyint stars
        int useful
        int funny
        int cool
        longtext text
        datetime date
    }

    BUSINESS_CATEGORY {
        varchar(32) business_id PK,FK
        varchar(255) category PK
    }

    USER_FRIEND {
        varchar(32) user_id PK,FK
        varchar(32) friend_id PK,FK
    }

    CHECKIN {
        varchar(32) business_id PK,FK
        longtext checkin_dates
    }

    RECOMMENDATION {
        bigint recommendation_id PK
        varchar(32) user_id FK
        varchar(32) business_id FK
        float recommendation_score
        varchar(100) algorithm
        int rank_position
        datetime created_at
    }

    USER ||--o{ REVIEW : writes
    BUSINESS ||--o{ REVIEW : receives

    BUSINESS ||--o{ BUSINESS_CATEGORY : has

    USER ||--o{ USER_FRIEND : source
    USER ||--o{ USER_FRIEND : friend

    BUSINESS ||--o| CHECKIN : has

    USER ||--o{ RECOMMENDATION : receives
    BUSINESS ||--o{ RECOMMENDATION : appears_in
```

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

The `recommendation` table will store derived results generated by the recommendation component.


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

### Major Specialization: Explainable Personalized Business Recommendation

Our major specialization focuses on developing an explainable personalized business recommendation system using the Yelp Open Dataset.

**Technical Approach**

We will implement a user-based collaborative filtering algorithm using review histories and ratings stored in the `review` table. For a selected target user, the system will:

1. Retrieve businesses previously reviewed by the target user and the ratings assigned.
2. Identify other users who reviewed the same businesses.
3. Calculate cosine similarity between the target user and other users from ratings of commonly reviewed businesses.
4. Retain similar users with at least three commonly reviewed businesses and positive similarity.
5. Find businesses highly rated by similar users but not yet reviewed by the target user.
6. Predict the target user's rating for each candidate business using a similarity-weighted average of ratings from similar users.
7. Rank candidate businesses and generate the Top 10 personalized recommendations.
8. Allow optional filtering by city and business category.
9. Store generated recommendation results in the `recommendation` table, including the user, business, algorithm, score, rank position, and creation time.

To make recommendations explainable, the system will show the number of similar users supporting each recommended business and the historical ratings from the most similar supporting users.

**Evaluation Plan**

We will evaluate prediction accuracy by hiding a subset of existing user reviews, predicting ratings for the hidden businesses, and comparing the predictions with the actual ratings. We will use Mean Absolute Error (MAE) to summarize prediction error. We will also evaluate recommendation coverage by reporting how many users receive recommendations and how many candidate businesses can be recommended.

**Expected Outcome**

The system will generate an up-to-Top-10 ranked list of businesses for a selected user. Each recommendation will show the business name, location, category, predicted rating, recommendation rank, the number of supporting similar users, and an explanation of the ratings that contributed to the result.

### Minor Specialization: Advanced SQL and Business Intelligence Analytics

Our minor specialization focuses on applying advanced SQL techniques to business intelligence analysis using the Yelp Open Dataset.

**Technical Approach**

We plan to use MySQL 8.0 to implement complex analytical queries involving multiple tables, including `business`, `review`, and `business_category`.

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
