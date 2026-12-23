-- Verify source coverage and relational integrity before reporting.
SELECT DATABASE() AS db_name, VERSION() AS server_version,
       (SELECT COUNT(*) FROM business) AS businesses,
       (SELECT COUNT(*) FROM business_category) AS category_links,
       (SELECT COUNT(*) FROM business_category c LEFT JOIN business b USING(business_id)
        WHERE b.business_id IS NULL) AS orphan_links,
       COUNT(*) AS reviews, MIN(r.date) AS first_date, MAX(r.date) AS last_date,
       SUM(r.date IS NULL) AS undated, SUM(r.stars NOT BETWEEN 1 AND 5 OR r.stars IS NULL) AS invalid_stars,
       SUM(b.business_id IS NULL) AS orphan_reviews
FROM review r IGNORE INDEX (idx_review_business_date)
LEFT JOIN business b USING(business_id);
