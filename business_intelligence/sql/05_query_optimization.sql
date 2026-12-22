-- Inventory the actual keys before comparing plans.
SELECT table_name, index_name, seq_in_index, column_name, non_unique
FROM information_schema.statistics
WHERE table_schema = DATABASE() AND table_name IN ('business', 'review', 'business_category')
ORDER BY table_name, index_name, seq_in_index;

-- Compare early aggregation with a join at review grain.
EXPLAIN
SELECT b.business_id, COUNT(*) AS reviews
FROM review r IGNORE INDEX (idx_review_business_date)
JOIN business b USING (business_id)
GROUP BY b.business_id HAVING COUNT(*) >= 20;

EXPLAIN ANALYZE
WITH counts AS (
    SELECT business_id, COUNT(*) AS reviews FROM review
    GROUP BY business_id HAVING COUNT(*) >= 20
)
SELECT b.business_id, c.reviews FROM counts c JOIN business b USING (business_id);
