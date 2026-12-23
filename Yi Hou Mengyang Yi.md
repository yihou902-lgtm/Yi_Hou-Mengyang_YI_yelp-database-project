# Yelp Business Intelligence and Personalized Recommendation System

Final Project, Phase II

Johns Hopkins University · Databases

| Team member | Section | Email |
| --- | --- | --- |
| Yi Hou | EN.601.615 | yhou31@jh.edu |
| Mengyang Yi | EN.601.615 | myi19@jh.edu |

### Application domain

We use Yelp reviews to help individuals discover businesses and to compare local markets. Users can inspect the ratings behind a recommendation. Analysts can compare review volume, satisfaction and consistency across businesses and years.

### How to view the results

Extract the project folder. Open recommendation/exports/demo.html in a browser to compare recommendations and inspect individual votes. Open business_intelligence/results/tables.md for the four business analyses. Both work offline.

### Contents

| Section | Page |
| --- | --- |
| 1. Changes Since Phase I | 2 |
| 2. Data Loading and Preprocessing | 2 |
| 3. Software and Hardware Environment | 3 |
| 4. User's Guide | 3 |
| 5. Major Specialization | 4–5 |
| 6. Minor Specialization | 6–10 |
| 7. Project Outputs and Screenshots | 11 |
| 8. Project Strengths | 11 |
| 9. Limitations and Future Work | 12 |
| 10. External Code and Acknowledgments | 12 |
| 11. Complete Source Code | 13 |
| Appendix A. Application and MySQL Workbench output | 14–24 |
| Appendix B. Annotated database schema | 25–29 |
| Appendix C. Phase I submission | 30–47 |

## 1. Changes Since Phase I

The team retained the seven-table design. Each review links a user to a business. The business_category and user_friend tables store category memberships and friendship links. The checkin table stores a business’s check-in history. The recommendation table holds the latest list that a user explicitly saved for a given algorithm.

Phase II counts distinct shared businesses, requires two supporters per candidate and makes saving optional. We added user-facing explanations, independent filters and holdout evaluation. For BI, we added explicit report limits, paired SQL implementations, automated checks and CSV exports. The full annotated schema appears in Appendix B.

## 2. Data Loading and Preprocessing

We obtained the Yelp Academic Dataset through Kaggle (see Section 10). The scripts import business, import User, Import Review and import_checkin.py read the JSON files. The helper yelp_paths.py resolves input paths. The category builder build_business_category_from_csv.py uses yelp_official_categories.csv and flags unrecognized labels. The script build_user_friend.py separates friend IDs. USER_GUIDE.md describes staging and validation before loading the relationship tables.

### Table 1. Data used for the two analyses

| Measure | Shared cleaned database |
| --- | --- |
| Reviews | 6,990,247 |
| Businesses | 150,346 |
| Category links | 663,357 |

Both modules use yelp_project. The BI validation records these counts. Its review dates range from February 16, 2005 to January 19, 2022. No ratings were outside 1–5, no dates were missing, and all review and category business IDs resolved. The source log reports 6,990,280 raw reviews and 33 unmatched records, accounting for the difference in counts.

The two modules use different units of analysis. For recommendations, repeated ratings by one person at one business become one vote. For market analysis, each review contributes to the measured volume. For example, Buendia Breakfast & Lunch Cafe has 22 reviews in its profile and 23 in the review table. We used the 23 individual records for both the count and the mean. The reason for the discrepancy is unknown.

## 3. Software and Hardware Environment

| Component | Recommendation | Business intelligence |
| --- | --- | --- |
| Processor | Apple M5 | Apple M5 Pro (Mac17,8) |
| Memory | 24 GB | 48 GiB |
| Operating system | macOS 27.2.1 | macOS 26.6.2 |
| Python | 3.14.4 | 3.14.10 |
| MySQL Server | 26.7.0 | 26.10.0 |
| Database tools | Connector/Python 26.10.0 | MySQL client 26.10.0 and Workbench |

The live check on MySQL 26.7.0 reproduced all 322 rows of the BI benchmark from 26.10.0 in order, allowing for 0 and 0.0 formatting. The target is MySQL 8.0.21 or later. We have not independently verified these results on MySQL 8.0.

## 4. User's Guide

### Offline results

Open the two files listed on the cover. In the demo, expand a business to see its supporters. The second list applies the Philadelphia and Restaurants filters. Section 7 lists the underlying exports.

### Live recommendation demo

Run the commands below from the extracted project root on macOS or Linux with Python 3.10+ and a local MySQL installation. Use the populated yelp_project database. The check reads existing tables. Enter the database password at the terminal prompt.

```sh
python3 -m pip install -r recommendation/requirements.txt
export MYSQL_DATABASE=yelp_project
python3 recommendation/load_sample.py --check
python3 recommendation/app.py
```

Open the printed address, normally http://127.0.0.1:8765/. Choose Find picks, expand a business, then try Philadelphia and Restaurants. Use Replace saved list only to overwrite the current snapshot. Stop the server with Ctrl+C. To run a new SQL evaluation in a separate folder, use the following command.

```sh
python3 recommendation/evaluation.py --size 100 --out recommendation/exports/sql_run
```

### BI reports

For a fresh full import, follow USER_GUIDE.md, including the checks for staged categories and friendships. With the MySQL client on PATH and the yelp login path pointing to an account with read access to yelp_project, run the following in a working copy. The benchmark replaces matching exports. To check existing files offline, skip the benchmark command.

```sh
cd business_intelligence
python3 scripts/export_results.py --benchmark
python3 scripts/validate.py
```

## 5. Major Specialization

### 5.1 Explainable personalized recommendations

The major specialization uses user-based collaborative filtering to recommend businesses the target user has not reviewed.

A user enters a Yelp ID and may specify a city, a category or both. We first average repeated reviews for each user and business. For the demonstration user, _BcWyKQL16ndpBdggh2kNA, the cleaned database contains ratings for 2,199 distinct businesses. This change prevents repeat visits from inflating the number of businesses two people share.

For each other user we compare ratings x and y on shared businesses only. Cosine similarity equals sum(x × y) divided by the square root of sum(x²) × sum(y²). We require at least three shared businesses and positive similarity. The demonstration user had 21,441 qualifying neighbors.

The scoring query passes these neighbors to MySQL through JSON_TABLE. NOT EXISTS excludes businesses the target has reviewed. Each remaining candidate needs votes from at least two distinct neighbors. A vote is the neighbor’s mean rating for that business, including low ratings. The predicted rating is the similarity-weighted mean of the votes.

### Scoring excerpt from recommendation/recommendation_queries.sql

```sql
SELECT business_id, COUNT(*) AS supporters,
       ROUND(SUM(rating*similarity)/SUM(similarity), 10) AS predicted
FROM votes GROUP BY business_id HAVING COUNT(*) >= 2
```

An EXISTS check applies the requested category without duplicating votes. The query applies both optional filters before ROW_NUMBER assigns ranks. It sorts by predicted rating, then by supporter count, then by business ID for deterministic ties. The interface shows up to ten results. Expanding a row reveals the individual ratings and similarity weights.

### Saving a ranked list

Browsing leaves the database unchanged. On an explicit save, the application locks the user row with SELECT FOR UPDATE and replaces that user’s previous yi_user_cosine_v1 list in one transaction. It divides predicted stars by five to satisfy the table’s score constraint. An error rolls back the replacement. Saving an empty list clears the previous results for this algorithm.

The implementation is in recommendation/recommender.py and recommendation/app.py. The read-only verification script checks ranking, filtering, explanation arithmetic and exclusion.

### 5.2 Recommendation results and evaluation

### Table 2. Unrestricted recommendations for the demonstration user

| Rank | Business | Supporters | Predicted | Yelp stars |
| --- | --- | --- | --- | --- |
| 1 | City & Suburbs Pest Control Company | 27 | 5.00 | 5.00 |
| 2 | Wise Guy | 27 | 5.00 | 5.00 |
| 3 | Jo Jo's Professional | 26 | 5.00 | 5.00 |
| 4 | Cirque du Soleil AMALUNA | 17 | 5.00 | 5.00 |
| 5 | Esposito's Porchetta | 16 | 5.00 | 5.00 |
| 6 | Cathedral Basilica of Saint Louis | 15 | 5.00 | 5.00 |
| 7 | Steves iPhone Repair | 15 | 5.00 | 5.00 |
| 8 | Haddon Culinary | 15 | 5.00 | 5.00 |
| 9 | Excel Physical Therapy - Center City | 15 | 5.00 | 4.50 |
| 10 | Kremer Eye Center | 14 | 5.00 | 4.50 |

All 187 supporting ratings were five stars. The top two businesses each had 27 supporters, so business ID broke the tie. Excel Physical Therapy ranked ninth with 15 five-star ratings despite a Yelp average of 4.50. Filtering for Philadelphia restaurants placed Fresh Donuts first.

### Leave-one-business-out evaluation

The current SQL evaluator selects the 100 users with the most distinct reviewed businesses. It hides each user's latest business, breaking timestamp ties by business ID, and removes all their reviews of it before computing similarity. It checks the full candidate set for a prediction before limiting the display to ten.

### Table 3. Archived NumPy evaluation on yelp_project

These results come from a separate batch experiment in recommendation/exports/previous_numpy_run/. We recalculated coverage and error from trials.csv. A new 100-user run of the current SQL evaluator remains pending.

| Measure | Result | Interpretation |
| --- | --- | --- |
| Full lists | 100/100 | All users received ten recommendations |
| Holdout coverage | 94/100 | Hidden businesses with a predicted rating |
| Mean absolute error | 0.659 stars | Average error across the 94 scored cases |

Six cases had no prediction and contributed no error term. Coverage does not measure how often a hidden business ranked in the top ten. For example, the archived estimate for Wolff's Apple House was 4.46 stars against an observed 4.25, an absolute error of 0.21 stars.

## 6. Minor Specialization

### 6.1 Advanced SQL and business intelligence — Query 5. Business performance and market opportunities

Which businesses outperform local peers despite lower review volume?

### Method

We defined a market as a city and category pair. To limit the influence of very small samples, we required at least 20 reviews per business. Across the database, 63,487 businesses met this threshold. We calculated the average rating and review count for each business before joining its categories. This order preserves the original review count when a business belongs to several categories.

Within each market, PERCENT_RANK ordered businesses by average rating and then by review count, both in descending order. We classified a business in the top group when its relative rank was at most 0.10. Ties can place more than 10% of businesses in this group.

We gave each eligible business equal weight when calculating its market’s mean rating. We then gave each market equal weight in the overall benchmarks. We flagged markets with above-average review volume and below-average ratings. Within each market, we also identified businesses with higher ratings and fewer reviews than the local averages.

### SQL excerpt from business_intelligence/sql/01_business_performance.sql

```sql
PERCENT_RANK() OVER (
    PARTITION BY bs.city, bs.category
    ORDER BY
        bs.avg_rating DESC,
        bs.review_count DESC
) AS performance_rank
```

### Table 4. First five candidates across city and category markets

| Business | City | Category | Reviews | Stars | Market mean |
| --- | --- | --- | --- | --- | --- |
| Buendia Breakfast & Lunch Cafe | Tucson | Restaurants | 23 | 5.00 | 3.53 |
| The Black Cat Tavern On 12th | Philadelphia | Nightlife | 42 | 4.86 | 3.60 |
| Petite Street | Reno | Restaurants | 37 | 5.00 | 3.60 |
| Bad Brother | Philadelphia | American (Traditional) | 97 | 4.80 | 3.44 |
| Peachtree Grill | Nashville | American (Traditional) | 71 | 4.89 | 3.54 |

### Findings and interpretation

After computing the benchmarks, we limited the display to markets with at least 1,000 eligible reviews. The first 100 results covered 100 markets and 93 distinct businesses. In Tucson, Buendia Breakfast & Lunch Cafe averaged 5.00 stars across 23 reviews. The average eligible restaurant earned 3.53 stars. The cafe merits further investigation, although 23 reviews provide limited evidence about its long-term performance.

Full output in business_intelligence/results/q5.csv and Appendix A, Figure 2.

### 6.2 Customer Satisfaction and Rating Trends (Query 6)

Where are negative ratings most common, and how have ratings changed?

### Method

We classified one- and two-star reviews as negative. We divided each restaurant’s total negative reviews by its total reviews, giving each review equal weight regardless of year. We retained the 20-review minimum and used RANK to identify the ten highest negative-share ranks. Ties produced 11 locations and 84 annual observations. Ratings declined in 22 observations relative to the previous observed year.

### SQL excerpt from business_intelligence/sql/02_customer_satisfaction.sql

```sql
rating_trends AS (
    SELECT business_id, review_year, yearly_review_count, yearly_avg_rating,
           LAG(review_year) OVER w AS previous_year,
           LAG(yearly_avg_rating) OVER w AS previous_avg_rating
    FROM annual
    WHERE review_year IS NOT NULL
    WINDOW w AS (PARTITION BY business_id ORDER BY review_year)
)
```

### Table 5. Annual ratings for one McDonald’s location, tied for rank 1

| Year | Reviews | Stars | Prior year | Prior mean | Change |
| --- | --- | --- | --- | --- | --- |
| 2012 | 2 | 1.50 | — | — | — |
| 2013 | 1 | 2.00 | 2012 | 1.50 | 0.50 |
| 2015 | 1 | 1.00 | 2013 | 2.00 | -1.00 |
| 2016 | 6 | 1.00 | 2015 | 1.00 | 0.00 |
| 2017 | 2 | 1.50 | 2016 | 1.00 | 0.50 |
| 2018 | 6 | 1.33 | 2017 | 1.50 | -0.17 |
| 2019 | 4 | 1.00 | 2018 | 1.33 | -0.33 |
| 2020 | 4 | 1.00 | 2019 | 1.00 | 0.00 |
| 2021 | 3 | 1.00 | 2020 | 1.00 | 0.00 |

### Findings and interpretation

The LAG function returned both the previous rating and its year. One McDonald’s location received 29 negative reviews out of 29. Its average fell from 2.00 in 2013 to 1.00 in 2015. Each year had only one review, and the location received none in 2014. The comparison spans two years and offers little evidence of a sustained decline. The finding applies to that location alone.

Full output in business_intelligence/results/q6.csv and Appendix A, Figure 3.

### 6.3 Multidimensional Business Analysis (Query 7)

How did Philadelphia’s ratings and review activity vary by category and year?

### Method

We compared Food and Restaurants in Philadelphia by calendar year. The query grouped dated reviews by city, category and year. WITH ROLLUP generated subtotals, and GROUPING identified the rows that combined all years within a category. We divided the sum of ratings by the number of reviews so that years with few reviews had proportionately less influence. The query returned 38 rows, including two all-years subtotals.

### SQL excerpt from business_intelligence/sql/03_multidimensional_analysis.sql

```sql
SELECT city, category,
       IF(GROUPING(yr), 'All Years', CAST(yr AS CHAR)) AS review_year,
       ROUND(SUM(points) / SUM(n), 2) AS avg_rating,
       SUM(n) AS review_count
FROM markets
GROUP BY city, category, yr WITH ROLLUP
HAVING GROUPING(city) = 0 AND GROUPING(category) = 0
```

### Table 6. Philadelphia, selected years and full-period subtotals

| Category | Year | Reviews | Mean stars |
| --- | --- | --- | --- |
| Food | 2019 | 28,182 | 3.97 |
| Food | 2020 | 14,252 | 3.97 |
| Food | 2021 | 14,819 | 3.98 |
| Food | 2022 | 750 | 3.98 |
| Food | All Years | 271,241 | 3.91 |
| Restaurants | 2019 | 72,203 | 3.89 |
| Restaurants | 2020 | 34,901 | 3.92 |
| Restaurants | 2021 | 36,783 | 3.88 |
| Restaurants | 2022 | 1,855 | 3.92 |
| Restaurants | All Years | 687,499 | 3.81 |

### Findings and interpretation

Philadelphia restaurants received 72,203 reviews in 2019, 34,901 in 2020 and 36,783 in 2021. Their average ratings were 3.89, 3.92 and 3.88, respectively. Review activity recovered slightly in 2021 but remained well below its 2019 level. The ratings stayed within a range of 0.04 stars. The available data cannot explain the change in review activity or establish how sales changed.

Across the full observation period, Food averaged 3.91 stars over 271,241 reviews. Restaurants averaged 3.81 stars over 687,499 reviews. A business can belong to both categories, so adding these counts would double-count some reviews. The 2022 observations end on January 19 and cannot support a full-year comparison.

Full output in business_intelligence/results/q7.csv and Appendix A, Figure 4.

### 6.4 Business Quality Scoring (Query 8)

How does review volume affect the ranking of highly rated businesses?

### Method

The quality score combines average rating, review volume and rating consistency. We included businesses with at least 20 reviews, including those without a category. We assigned 60% of the score to mean rating, 20% to volume and 20% to consistency. These weights express our preference for customer satisfaction and remain open to evaluation.

We converted the mean rating to a scale from zero to one by subtracting one and dividing by four. For volume, we took the natural logarithm of one plus the review count and divided it by the largest such value among eligible businesses. The logarithm reduces the influence of unusually high counts. For consistency, we subtracted half the population standard deviation from one. A rating scale from one to five has a maximum population standard deviation of two.

### SQL excerpt from business_intelligence/sql/04_business_quality_scoring.sql

```sql
ROUND(
    0.6 * rating_score +
    0.2 * volume_score +
    0.2 * consistency_score,
    4
) AS quality_score
```

### Table 7. Top five businesses by composite quality score

| Business | City | Stars | Reviews | Std. dev. | Score |
| --- | --- | --- | --- | --- | --- |
| Sustainable Wine Tours | Santa Barbara | 4.98 | 365 | 0.23 | 0.9062 |
| Walls Jewelry Repairing | Nashville | 5.00 | 114 | 0 | 0.9061 |
| ella & louie flowers | Santa Barbara | 5.00 | 104 | 0 | 0.9041 |
| Drink & Learn | New Orleans | 5.00 | 90 | 0 | 0.9009 |
| Steves iPhone Repair | Cherry Hill | 5.00 | 78 | 0 | 0.8977 |

### Findings and interpretation

Among the 100 highest scores, Sustainable Wine Tours ranked first at 0.9062 with 365 reviews and a mean of 4.98. Walls Jewelry Repairing ranked second at 0.9061 with 114 reviews and a perfect mean of 5.00. The first business’s greater volume offset its lower mean and higher variation. A difference of 0.0001 warrants testing alternative weights before drawing a firm conclusion.

Full output in business_intelligence/results/q8.csv and Appendix A, Figure 5.

### 6.5 Query Optimization and Validation

We inspected existing indexes and compared two SQL implementations of each query. The review index on business_id and date supports counts by business but lacks the stars column. For broad rating scans, both versions excluded this index from the optimizer’s choices. We used EXPLAIN to inspect query plans and EXPLAIN ANALYZE to verify the count of eligible businesses.

### Table 8. Paired execution times in seconds

| Query | Rows | Baseline | Selected | Time saved | Ordered match |
| --- | --- | --- | --- | --- | --- |
| Q5 | 100 | 133.808 | 48.695 | 63.6% | Yes |
| Q6 | 84 | 45.457 | 35.114 | 22.8% | Yes |
| Q7 | 38 | 30.152 | 26.753 | 11.3% | Yes |
| Q8 | 100 | 43.432 | 17.960 | 58.6% | Yes |

Query 5 reduced elapsed time from 133.808 to 48.695 seconds by aggregating reviews before retrieving business profiles. Query 8 used the same approach and reduced elapsed time from 43.432 to 17.960 seconds. Query 6 reused annual counts for the overall negative share, reducing elapsed time from 45.457 to 35.114 seconds.

For Query 7, grouping by business and year before joining categories took 30.152 seconds. Direct aggregation took 26.753 seconds. We selected the direct approach for the Philadelphia comparison because it avoided an extra intermediate result.

All 322 returned rows matched in value and order across the paired implementations. This check covered the reported results only. Each timing represents one run including client startup and data transfer. The selected version ran first except for Query 7. Some tests overlapped, and cache conditions varied. Repeated trials in alternating order would provide more reliable performance estimates.

### Evidence and interpretation

The largest observed saving was 85.113 seconds for Q5. Q7 illustrates why early aggregation should be tested for each filter. The timing log in business_intelligence/results/timings.csv covers the command-line runs. Workbench screenshots record separate executions. Figure 6 shows the eligibility diagnostic, which returned 63,487 businesses.

## 7. Project Outputs and Screenshots

### Recommendation outputs

The live SQL check reproduced all ten business IDs in rank order. It also verified the weighted scores, exclusion of reviewed businesses, individual and combined filters, and behavior for an unknown user. Appendix A, R1–R5 (pp. 14–18), shows the search, ranking, explanation, filters and review history.

| Files in recommendation/exports/ | Contents |
| --- | --- |
| history.csv and neighbors.csv | 2,199 reviewed businesses and 21,441 similar users |
| top10.csv and explanations.csv | Ten ranked businesses and 187 supporting votes |
| demo.html and screenshots/ | Offline results and five interface captures |
| previous_numpy_run/ | Archived trials.csv and metrics.csv for Table 3 |

### Business intelligence outputs

The four business reports returned 322 rows. Each row matched its reference query in value and position. The files below are in business_intelligence/results/.

| File | Rows | Unit of analysis |
| --- | --- | --- |
| q5.csv | 100 | Business and local market |
| q6.csv | 84 | Restaurant location and observed year |
| q7.csv | 38 | Category and year, including two subtotals |
| q8.csv | 100 | Business ranked by composite score |

The validation and index exports document the source tables. The timing log and execution plans support the performance comparison. Appendix A, Figures 1–6 (pp. 19–24), shows validation, Q5–Q8 and the execution plan. The original paginated captures are in business_intelligence/screenshots/Workbench.pdf.

## 8. Project Strengths

1. Every recommendation includes the votes and weights needed to reproduce its score. Repeated visits count once per neighbor and business.

2. Filtering precedes ranking. Transactional replacement keeps saved lists consistent, even if a write fails.

3. The evaluation reports how often a hidden item can be scored alongside the error on scored cases. The BI reports expose sample sizes and the preceding observation year.

4. Paired SQL implementations let readers check whether a faster plan preserved the reported results. The offline exports make the evidence accessible without a database server.

## 9. Limitations and Future Work

1. The most active users have unusually rich review histories. Test random samples and report top-ten hit rates for users with different activity levels.

2. Unanimous votes from a few neighbors can produce ties. Compare predictions with a business-mean baseline and shrink estimates toward it when support is low.

3. Cities can share names and businesses can belong to several categories. Include state in market definitions, avoid adding overlapping categories and compare complete years.

4. Review activity alone cannot establish demand. Compare it with traffic or sales, test alternative quality weights and impose minimum annual sample sizes.

5. Repeat timing trials in alternating order under controlled conditions and compare full outputs beyond the display limits.

### Interpreting the results

The recommendation example and the market analysis expose a common problem with star ratings. Twenty-seven unanimous votes yielded a 5.00 prediction for the first recommendation. In Tucson, 23 reviews yielded a 5.00 business mean. The first number estimates one user’s preference. The second summarizes observed ratings. In both cases, the supporting observations help readers judge how much confidence to place in the score.

## 10. External Code and Acknowledgments

The Yelp Academic Dataset came from Kaggle at https://www.kaggle.com/datasets/yelp-dataset/yelp-dataset/data. The team built on its Phase I work for this course and reports no additional code borrowed from other authors, courses, research or employment. External software includes MySQL Server, the MySQL client, Workbench, Connector/Python and the Python standard library. The earlier batch evaluation used NumPy.

OpenAI Codex assisted with recommendation code, SQL adaptation, import paths, testing, benchmarking, output checks, screenshots, schema annotations, documentation and preparation of this report. SOURCES.md lists the data and software sources.

## 11. Complete Source Code

The complete SQL and Python files are in the project directory. The excerpts in Sections 5 and 6 illustrate individual operations. Use the files below to run the system. All paths start at the project root. The original import scripts and the schema file have no filename extension.

### Database definition, acquisition and preprocessing

| File at the project root | Purpose |
| --- | --- |
| Create database1 | Executable seven-table schema reproduced in Appendix B |
| phase1_representative_queries.sql | Original analytical and recommendation queries |
| yelp_paths.py | Locate and check the source JSON files |
| import business, import User, Import Review | Load profiles, users and review records |
| import_checkin.py | Load check-in histories |
| build_business_category_from_csv.py | Build category links using yelp_official_categories.csv |
| build_user_friend.py | Prepare user friendship links |

### Recommendation code

| File under recommendation/ | Purpose |
| --- | --- |
| load_sample.py, database.py | Check the cleaned tables and connect to MySQL |
| recommendation_queries.sql | History, neighbor selection, ranking and storage SQL |
| recommendation_ddl.sql | Reference definition of the recommendation table |
| recommender.py | Bind SQL parameters and save a ranked list atomically |
| app.py | Run the local recommendation interface |
| evaluation.py, verify.py | Evaluate holdouts and check behavior on the cleaned database |
| exports/demo.html | Inspect the cleaned database example offline |

### Business intelligence code

| File under business_intelligence/ | Purpose |
| --- | --- |
| sql/00_data_validation.sql | Check source records and references |
| sql/01_business_performance.sql | Q5 market benchmarks and rankings |
| sql/02_customer_satisfaction.sql | Q6 negative shares and rating changes |
| sql/03_multidimensional_analysis.sql | Q7 annual groups and subtotals |
| sql/04_business_quality_scoring.sql | Q8 normalized quality scores |
| sql/baseline/ | Four comparison queries with the same 01–04 filenames |
| sql/05_query_optimization.sql | Index inventory and query plan diagnostics |
| sql/run_all.sql | Run validation and all four reports |
| scripts/export_results.py, scripts/validate.py | Export, benchmark and verify results |

Each module has its own README.md and requirements.txt. USER_GUIDE.md covers setup and execution. SOURCES.md documents the data, software and assistance used.

## Appendix A. Recommendation output R1

Enter a Yelp user ID in the live application. Leave both optional fields blank for an unrestricted search, or enter a city and a category to narrow the results.

![Recommendation output R1](recommendation/exports/screenshots/01-search.jpg)

## Appendix A. Recommendation output R2

The offline export shows ten predictions for a user with 2,199 reviewed businesses and 21,441 neighbors. The first two businesses each have 27 supporters.

![Recommendation output R2](recommendation/exports/screenshots/02-ranking.jpg)

## Appendix A. Recommendation output R3

All 27 supporters gave the first business five stars. The similarity weights vary, but a weighted mean of identical ratings remains 5.00.

![Recommendation output R3](recommendation/exports/screenshots/03-explanation.jpg)

## Appendix A. Recommendation output R4

Applying both Philadelphia and Restaurants before ranking produces a new top ten. Fresh Donuts ranks first and Dolores ranks tenth.

![Recommendation output R4](recommendation/exports/screenshots/04-filter.jpg)

## Appendix A. Recommendation output R5

The review history lists one row per business. The latest entry, Wolff’s Apple House, averages 4.25 stars. The holdout test hides every visit to that business for this user.

![Recommendation output R5](recommendation/exports/screenshots/05-history.jpg)

## Appendix A. Figure 1. Source validation

The validation query checks review dates, rating bounds and missing business references.

![Source validation](business_intelligence/screenshots/01_validation.png)

## Appendix A. Figure 2. Market opportunities

The 100 displayed business-category pairs cover 93 distinct businesses. This image joins successive Workbench captures. See the corresponding CSV for unabridged field values.

![Market opportunities](business_intelligence/screenshots/02_q5.png)

## Appendix A. Figure 3. Customer satisfaction

The 84 annual rows include 11 locations across the first ten negative-share ranks. This image joins successive Workbench captures. See the corresponding CSV for unabridged field values.

![Customer satisfaction](business_intelligence/screenshots/03_q6.png)

## Appendix A. Figure 4. Philadelphia market activity

The 38 rows include a separate all-years subtotal for each category. This image joins successive Workbench captures. See the corresponding CSV for unabridged field values.

![Philadelphia market activity](business_intelligence/screenshots/04_q7.png)

## Appendix A. Figure 5. Business quality scores

The grid contains the 100 highest scores after applying the 20-review minimum. This image joins successive Workbench captures. See the corresponding CSV for unabridged field values.

![Business quality scores](business_intelligence/screenshots/05_q8.png)

## Appendix A. Figure 6. Eligibility count and execution plan

The count-only EXPLAIN ANALYZE query returned 63,487 eligible businesses.

![Eligibility count and execution plan](business_intelligence/screenshots/06_optimization.png)

## Appendix B. Current schema and business profiles

The following definitions reproduce Create database1. Each of the 58 columns has an illustrative value in a SQL comment. These examples describe field formats and do not insert data.

```sql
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
```

## Appendix B. User profiles

```sql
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
```

## Appendix B. Reviews and category links

```sql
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
```

## Appendix B. Friendships and check-ins

```sql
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
```

## Appendix B. Saved recommendations

```sql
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
```

## Appendix C. Phase I submission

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

![Yelp entity–relationship diagram](phase1_er_diagram.svg)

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
