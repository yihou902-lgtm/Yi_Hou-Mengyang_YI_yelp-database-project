CREATE TABLE recommendation (
    recommendation_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT, -- Example 1
    user_id VARCHAR(32) NOT NULL, -- Example _BcWyKQL16ndpBdggh2kNA
    business_id VARCHAR(32) NOT NULL, -- Example 9EgoCSRFfXUEGiJWFQLJ1w
    recommendation_score FLOAT NOT NULL, -- Example 0.96 (4.8 stars divided by 5)
    algorithm VARCHAR(100) NOT NULL, -- Example yi_user_cosine_v1
    rank_position INT NOT NULL, -- Example 1
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP, -- Example 2026-12-22 15:00:00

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
