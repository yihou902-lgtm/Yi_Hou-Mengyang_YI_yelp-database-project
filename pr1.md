FINAL PROJECT PHASE I

1. Team Members

Yi Hou and Mengyang Yi

2. Target Domain
 
This project develops a Yelp-based database system that integrates personalized business recommendations and business intelligence analysis using the Yelp Academic Dataset. The system aims to help users discover suitable businesses while providing insights into business performance, customer satisfaction, and market trends.

3. Personalized Recommendation Questions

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

(4) Relational Data Model and Preliminary SQL Implementation

Our project, Yelp Business Intelligence and Personalized Recommendation System, uses MySQL 8.0 to implement a relational database based on the Yelp Open Dataset.

The database is designed to support two major functions: personalized business recommendations and business intelligence analysis. It integrates business information, user profiles, customer reviews, business categories, sentiment analysis results, and personalized recommendations.

The relational database consists of six main tables:

business: Stores business identifiers, names, addresses, geographical information, ratings, review counts, operating status, attributes, categories, and business hours.

user: Stores user profiles, review statistics, account history, social connections, and compliment counts.

review: Stores individual reviews, including the reviewing user, associated business, star rating, review text, voting statistics, and review date.

business_category: Represents the many-to-many relationship between businesses and their categories.

review_sentiment: Stores sentiment classification results, sentiment scores, confidence scores, model information, and analysis timestamps for reviews.

recommendation: Stores personalized recommendation results, including recommendation scores, algorithms, ranking positions, and generation timestamps.

4.2 Primary Keys and Foreign Keys

The database uses primary keys to uniquely identify records and foreign keys to maintain referential integrity between related tables.

<img width="1402" height="604" alt="image" src="https://github.com/user-attachments/assets/47166668-0102-45ec-a306-fbba4690eab3" />



The business_category table uses a composite primary key to prevent duplicate category assignments for the same business.

The recommendation table uses an auto-incrementing primary key and a unique constraint on (user_id, business_id, algorithm) to prevent duplicate recommendations for the same user, business, and algorithm.

4.3 Data Integrity Constraints

The database implements several integrity constraints:

Primary key constraints ensure that each record can be uniquely identified.

Foreign key constraints preserve relationships between businesses, users, reviews, sentiment results, and recommendations.

NOT NULL constraints enforce required values, including identifiers, review ratings, sentiment labels, and recommendation scores.

CHECK constraints restrict review ratings to the range 1–5, sentiment scores to −1 through 1, confidence scores to 0–1 when provided, recommendation scores to 0–1, and recommendation ranks to positive integers.

Unique constraints prevent duplicate user–business–algorithm recommendation combinations.

Cascading updates and deletions are configured for business categories, review sentiment results, and recommendations where specified in the schema.

4.4 Indexing Strategy

Indexes are used to support efficient filtering, joining, and ranking operations.

The database includes indexes on business locations and ratings, review users and business dates, business categories, sentiment labels, and recommendation rankings.

These indexes are intended to improve performance for business intelligence queries, customer satisfaction analysis, and personalized recommendation retrieval.

4.5 Preliminary SQL Implementation

The relational schema has been implemented using MySQL Data Definition Language (DDL), including CREATE TABLE, PRIMARY KEY, FOREIGN KEY, UNIQUE, CHECK, and CREATE INDEX-equivalent index definitions.

The complete SQL DDL statements for the six tables are included below as part of the preliminary database implementation. The schema may be extended or optimized during Phase II as the analytical and recommendation components are developed.

4.6 SQL Data Definition Language (DDL)

-- 1. Business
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

-- 2. User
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

-- 3. Review
CREATE TABLE review (
    review_id VARCHAR(32) NOT NULL,
    user_id VARCHAR(32) NOT NULL,
    business_id VARCHAR(32) NOT NULL,
    stars TINYINT UNSIGNED NOT NULL,
    useful INT,
    funny INT,
    cool INT,
    `text` LONGTEXT,
    `date` DATETIME,
    PRIMARY KEY (review_id),
    KEY idx_review_user (user_id),
    KEY idx_review_business_date (business_id, `date`),
    CONSTRAINT fk_review_business
        FOREIGN KEY (business_id)
        REFERENCES business(business_id),
    CONSTRAINT fk_review_user
        FOREIGN KEY (user_id)
        REFERENCES `user`(user_id),
    CONSTRAINT chk_review_stars
        CHECK (stars BETWEEN 1 AND 5)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 4. Business Category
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

-- 5. Review Sentiment
CREATE TABLE review_sentiment (
    review_id VARCHAR(32) NOT NULL,
    sentiment_label VARCHAR(20) NOT NULL,
    sentiment_score FLOAT NOT NULL,
    confidence_score FLOAT,
    model_name VARCHAR(100) NOT NULL,
    analyzed_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (review_id),
    KEY idx_sentiment_label (sentiment_label),
    CONSTRAINT fk_sentiment_review
        FOREIGN KEY (review_id)
        REFERENCES review(review_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    CONSTRAINT chk_confidence_score
        CHECK (
            confidence_score IS NULL
            OR confidence_score BETWEEN 0 AND 1
        ),
    CONSTRAINT chk_sentiment_label
        CHECK (
            sentiment_label IN (
                'Positive', 'Neutral', 'Negative'
            )
        ),
    CONSTRAINT chk_sentiment_score
        CHECK (sentiment_score BETWEEN -1 AND 1)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 6. Recommendation
CREATE TABLE recommendation (
    recommendation_id BIGINT UNSIGNED
        NOT NULL AUTO_INCREMENT,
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

4.7 ER Diagram
<img width="1750" height="1460" alt="image" src="https://github.com/user-attachments/assets/6f8828af-d732-47b6-98ff-3f3345a53731" />

