-- Named statements bound by recommender.py using MySQL Connector parameters.
-- name: history
-- Q1. Collapse repeat visits so one business gets one vote.
SELECT r.business_id, b.name, b.city, AVG(r.stars) AS rating, MAX(r.date) AS last_visit
FROM review r JOIN business b USING (business_id)
WHERE r.user_id = %(uid)s
GROUP BY r.business_id,b.name,b.city
ORDER BY last_visit DESC, r.business_id

-- name: neighbors
-- Q2-3. Exclude the complete held-out business before forming any pairs.
WITH target AS (
 SELECT business_id, AVG(stars) AS x FROM review
 WHERE user_id = %(uid)s AND NOT (business_id <=> %(hidden)s)
 GROUP BY business_id
), paired AS (
 SELECT r.user_id, t.business_id, t.x, AVG(r.stars) AS y
 FROM target t JOIN review r USING (business_id)
 WHERE r.user_id <> %(uid)s
 GROUP BY r.user_id,t.business_id,t.x
)
SELECT user_id, COUNT(*) AS shared,
 SUM(x*y) / NULLIF(SQRT(SUM(x*x)*SUM(y*y)),0) AS similarity
FROM paired GROUP BY user_id
HAVING shared >= 3 AND similarity > 0
ORDER BY similarity DESC, shared DESC, user_id

-- name: candidates
-- Q4-8. Pass the same neighbors displayed by the UI as a bound JSON array.
WITH seen AS (
 SELECT DISTINCT business_id FROM review
 WHERE user_id=%(uid)s AND NOT (business_id <=> %(hidden)s)
), votes AS (
 SELECT r.business_id, n.user_id, n.similarity, AVG(r.stars) AS rating
 FROM JSON_TABLE(%(neighbors)s, '$[*]' COLUMNS (
   user_id VARCHAR(32) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci PATH '$.user_id',
   similarity DOUBLE PATH '$.similarity'
 )) AS n JOIN review r ON r.user_id=n.user_id COLLATE utf8mb4_unicode_ci
 WHERE NOT EXISTS (SELECT 1 FROM seen WHERE seen.business_id=r.business_id)
 GROUP BY r.business_id,n.user_id,n.similarity
), scores AS (
 -- Keep all votes, including low ratings, to avoid inflating predictions.
 SELECT business_id, COUNT(*) AS supporters,
        ROUND(SUM(rating*similarity)/SUM(similarity), 10) AS predicted
 FROM votes GROUP BY business_id HAVING COUNT(*) >= 2
), ranked AS (
 SELECT ROW_NUMBER() OVER (ORDER BY s.predicted DESC,s.supporters DESC,s.business_id) AS position_no,
        s.*, b.name, b.city, b.state,
        (SELECT GROUP_CONCAT(bc.category ORDER BY bc.category SEPARATOR ', ')
         FROM business_category bc WHERE bc.business_id=s.business_id) AS categories,
        b.stars AS yelp_stars
 FROM scores s JOIN business b USING (business_id)
 WHERE (%(city)s IS NULL OR b.city=%(city)s)
 AND (%(category)s IS NULL OR EXISTS (
   SELECT 1 FROM business_category bc
   WHERE bc.business_id=b.business_id AND bc.category=%(category)s
 ))
)
SELECT k.*,v.user_id AS supporter,v.rating,v.similarity
FROM ranked k JOIN votes v USING (business_id)
WHERE k.position_no <= 10 OR %(evaluate)s=1
ORDER BY k.position_no,v.similarity DESC,v.user_id

-- name: cohort
-- Deterministic sample of active users for a leave-one-business-out test.
SELECT user_id, COUNT(DISTINCT business_id) AS businesses FROM review
GROUP BY user_id HAVING businesses >= 10
ORDER BY businesses DESC,user_id LIMIT %(size)s

-- name: lock
SELECT user_id FROM `user` WHERE user_id=%s FOR UPDATE

-- name: clear
-- Replace this algorithm's snapshot only, within the same transaction.
DELETE FROM recommendation WHERE user_id=%s AND algorithm=%s

-- name: save
INSERT INTO recommendation (user_id,business_id,recommendation_score,algorithm,rank_position)
VALUES (%s,%s,%s,%s,%s)
