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

4. Relational Data Model and Preliminary SQL Implementation
4.1 Database Design Overview
Our project, Yelp Business Intelligence and Personalized Recommendation System, uses MySQL 8.0 to implement a relational database based on the Yelp Open Dataset.

The database is designed to support two primary functions:
1. Business Intelligence: Analyzing business performance, customer satisfaction, rating trends, market opportunities, and business quality across different locations and categories.
2. Personalized Recommendation: Analyzing user preferences, review histories, social relationships, and business characteristics to generate personalized recommendations.
The relational schema consists of eight tables: business, user, review, business_category, user_friend, checkin, review_sentiment, and recommendation.

The database separates core Yelp records, multi-valued relationships, and derived analytical results to support efficient querying and data integrity.
4.2 Relational Schema
The eight relational tables are described below.

<img width="1506" height="1066" alt="image" src="https://github.com/user-attachments/assets/e977e4c0-662d-4f7e-ae5b-dee233c2cbcc" />

4.3 Primary Keys and Foreign Keys
Primary keys uniquely identify records, while foreign keys establish relationships between tables and maintain referential integrity.

<img width="1482" height="790" alt="image" src="https://github.com/user-attachments/assets/0a7d8d72-7e43-4cf6-bc7f-ed01d62e85e7" />

4.4 Relationship Design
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

4.5 Data Integrity Constraints

The database ensures data integrity through primary keys, foreign keys, NOT NULL, CHECK, and UNIQUE constraints.

Primary keys uniquely identify records, while foreign keys maintain relationships between tables. CHECK constraints validate review ratings (1–5), sentiment scores (−1 to 1), and recommendation scores (0–1). UNIQUE constraints prevent duplicate recommendations, and cascading operations maintain consistency when related records are updated or deleted.

4.6 Indexing Strategy

Indexes are created on frequently queried attributes, including business locations, ratings, review dates, categories, user friendships, and recommendation rankings.

These indexes improve the efficiency of joins, filtering, and analytical queries on large Yelp datasets.

4.7 Preliminary SQL Implementation

The database is implemented in MySQL 8.0 using SQL DDL statements. The following CREATE TABLE statements define the attributes, data types, primary keys, foreign keys, and constraints for all eight tables.

4.8 SQL DDL — Complete Table Definitions

-- 1. BUSINESS
CREATE TABLE business (
    business_id VARCHAR(32) NOT NULL,
    name VARCHAR(255) NOT NULL,
    address VARCHAR(500) DEFAULT NULL,
    city VARCHAR(120) DEFAULT NULL,
    state VARCHAR(20) DEFAULT NULL,
    postal_code VARCHAR(20) DEFAULT NULL,
    latitude DECIMAL(10,7) DEFAULT NULL,
    longitude DECIMAL(10,7) DEFAULT NULL,
    stars DECIMAL(2,1) DEFAULT NULL,
    review_count INT UNSIGNED DEFAULT 0,
    is_open TINYINT(1) DEFAULT NULL,
    attributes JSON DEFAULT NULL,
    categories TEXT,
    hours JSON DEFAULT NULL,

    PRIMARY KEY (business_id),
    KEY idx_business_city_state (city, state),
    KEY idx_business_stars (stars)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


-- 2. USER
CREATE TABLE `user` (
    user_id VARCHAR(32) NOT NULL,
    name VARCHAR(255) DEFAULT NULL,
    review_count INT UNSIGNED DEFAULT 0,
    yelping_since DATETIME DEFAULT NULL,
    useful INT UNSIGNED DEFAULT 0,
    funny INT UNSIGNED DEFAULT 0,
    cool INT UNSIGNED DEFAULT 0,
    elite TEXT,
    friends LONGTEXT,
    fans INT UNSIGNED DEFAULT 0,
    average_stars DECIMAL(3,2) DEFAULT NULL,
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


-- 3. REVIEW
CREATE TABLE review (
    review_id VARCHAR(32) NOT NULL,
    user_id VARCHAR(32) NOT NULL,
    business_id VARCHAR(32) NOT NULL,
    stars TINYINT UNSIGNED NOT NULL,
    useful INT DEFAULT NULL,
    funny INT DEFAULT NULL,
    cool INT DEFAULT NULL,
    text LONGTEXT,
    date DATETIME DEFAULT NULL,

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


-- 4. BUSINESS_CATEGORY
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


-- 5. USER_FRIEND
CREATE TABLE user_friend (
    user_id VARCHAR(32) NOT NULL,
    friend_id VARCHAR(32) NOT NULL,

    PRIMARY KEY (user_id, friend_id),
    KEY idx_friend_id (friend_id),

    CONSTRAINT fk_user_friend_staging_friend
        FOREIGN KEY (friend_id)
        REFERENCES `user`(user_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,

    CONSTRAINT fk_user_friend_staging_user
        FOREIGN KEY (user_id)
        REFERENCES `user`(user_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


-- 6. CHECKIN
CREATE TABLE checkin (
    business_id VARCHAR(32) NOT NULL,
    checkin_dates LONGTEXT,

    PRIMARY KEY (business_id),

    CONSTRAINT fk_checkin_business
        FOREIGN KEY (business_id)
        REFERENCES business(business_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


-- 7. REVIEW_SENTIMENT
CREATE TABLE review_sentiment (
    review_id VARCHAR(32) NOT NULL,
    sentiment_label VARCHAR(20) NOT NULL,
    sentiment_score FLOAT NOT NULL,
    confidence_score FLOAT DEFAULT NULL,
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
            sentiment_label IN
            ('Positive', 'Neutral', 'Negative')
        ),

    CONSTRAINT chk_sentiment_score
        CHECK (sentiment_score BETWEEN -1 AND 1)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


-- 8. RECOMMENDATION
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

4.9 Entity–Relationship Diagram

<img width="1580" height="1042" alt="image" src="https://github.com/user-attachments/assets/f4ade44b-aac2-4cc8-bcb4-a22d5ab9a546" />

5.


6.Data Loading Plan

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
