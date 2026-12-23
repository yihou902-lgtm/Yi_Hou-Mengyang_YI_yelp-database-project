-- Yelp Business Intelligence and Personalized Recommendation System
-- Schema aligned with pr1.md (MySQL 8.0+)
-- Field examples are illustrative. This script creates empty tables.

CREATE DATABASE IF NOT EXISTS yelp_project
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE yelp_project;

CREATE TABLE business (
    business_id VARCHAR(32) NOT NULL, -- Example 'biz_001'
    name VARCHAR(255) NOT NULL, -- Example 'Market Street Cafe'
    address VARCHAR(500), -- Example '100 Market St'
    city VARCHAR(120), -- Example 'Philadelphia'
    state VARCHAR(20), -- Example 'PA'
    postal_code VARCHAR(20), -- Example '19106'
    latitude DECIMAL(10,7), -- Example 39.9495000
    longitude DECIMAL(10,7), -- Example -75.1420000
    stars DECIMAL(2,1), -- Example 4.5
    review_count INT UNSIGNED DEFAULT 0, -- Example 82
    is_open TINYINT(1), -- Example 1
    attributes JSON, -- Example {"OutdoorSeating":"True"}
    categories TEXT, -- Example 'Restaurants, Cafes'
    hours JSON, -- Example {"Friday":"8:00-18:00"}

    PRIMARY KEY (business_id),
    KEY idx_business_city_state (city, state),
    KEY idx_business_stars (stars)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE `user` (
    user_id VARCHAR(32) NOT NULL, -- Example 'user_001'
    name VARCHAR(255), -- Example 'Alex'
    review_count INT UNSIGNED DEFAULT 0, -- Example 35
    yelping_since DATETIME, -- Example '2016-02-01 09:30:00'
    useful INT UNSIGNED DEFAULT 0, -- Example 17
    funny INT UNSIGNED DEFAULT 0, -- Example 4
    cool INT UNSIGNED DEFAULT 0, -- Example 9
    elite TEXT, -- Example '2019,2020'
    friends LONGTEXT, -- Example 'user_002, user_003'
    fans INT UNSIGNED DEFAULT 0, -- Example 3
    average_stars DECIMAL(3,2), -- Example 4.23
    compliment_hot INT UNSIGNED DEFAULT 0, -- Example 2
    compliment_more INT UNSIGNED DEFAULT 0, -- Example 1
    compliment_profile INT UNSIGNED DEFAULT 0, -- Example 0
    compliment_cute INT UNSIGNED DEFAULT 0, -- Example 0
    compliment_list INT UNSIGNED DEFAULT 0, -- Example 1
    compliment_note INT UNSIGNED DEFAULT 0, -- Example 5
    compliment_plain INT UNSIGNED DEFAULT 0, -- Example 3
    compliment_cool INT UNSIGNED DEFAULT 0, -- Example 4
    compliment_funny INT UNSIGNED DEFAULT 0, -- Example 2
    compliment_writer INT UNSIGNED DEFAULT 0, -- Example 1
    compliment_photos INT UNSIGNED DEFAULT 0, -- Example 6

    PRIMARY KEY (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE review (
    review_id VARCHAR(32) NOT NULL, -- Example 'rev_001'
    user_id VARCHAR(32) NOT NULL, -- Example 'user_001'
    business_id VARCHAR(32) NOT NULL, -- Example 'biz_001'
    stars TINYINT UNSIGNED NOT NULL, -- Example 5
    useful INT, -- Example 1
    funny INT, -- Example 0
    cool INT, -- Example 2
    text LONGTEXT, -- Example 'The coffee was excellent.'
    `date` DATETIME, -- Example '2021-03-08 10:15:00'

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

CREATE TABLE business_category (
    business_id VARCHAR(32) NOT NULL, -- Example 'biz_001'
    category VARCHAR(255) NOT NULL, -- Example 'Cafes'

    PRIMARY KEY (business_id, category),
    KEY idx_category (category),

    CONSTRAINT fk_category_business
        FOREIGN KEY (business_id)
        REFERENCES business(business_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE user_friend (
    user_id VARCHAR(32) NOT NULL, -- Example 'user_001'
    friend_id VARCHAR(32) NOT NULL, -- Example 'user_002'

    PRIMARY KEY (user_id, friend_id),
    KEY idx_friend_id (friend_id),

    CONSTRAINT fk_user_friend_user
        FOREIGN KEY (user_id)
        REFERENCES `user`(user_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    CONSTRAINT fk_user_friend_friend
        FOREIGN KEY (friend_id)
        REFERENCES `user`(user_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE checkin (
    business_id VARCHAR(32) NOT NULL, -- Example 'biz_001'
    checkin_dates LONGTEXT, -- Example '2020-05-02 09:00:00, 2021-02-04 08:15:00'

    PRIMARY KEY (business_id),

    CONSTRAINT fk_checkin_business
        FOREIGN KEY (business_id)
        REFERENCES business(business_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE recommendation (
    recommendation_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT, -- Example 1
    user_id VARCHAR(32) NOT NULL, -- Example 'user_001'
    business_id VARCHAR(32) NOT NULL, -- Example 'biz_002'
    recommendation_score FLOAT NOT NULL, -- Example 0.96
    algorithm VARCHAR(100) NOT NULL, -- Example 'yi_user_cosine_v1'
    rank_position INT NOT NULL, -- Example 1
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP, -- Example '2026-12-22 15:00:00'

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
