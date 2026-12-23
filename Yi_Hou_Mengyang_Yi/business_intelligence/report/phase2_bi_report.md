# Phase II: Advanced SQL and Business Intelligence Analytics

Yi Hou and Mengyang Yi  
Johns Hopkins University, Databases  
Minor Specialization

## 1. Project Overview

Our project uses Yelp reviews to support two decisions. The personalized recommendation component estimates which businesses an individual user might like. The business intelligence component examines how businesses perform relative to their peers and how customer ratings change over time. This report presents the second component.

Review volume and customer satisfaction can move in different directions. In Philadelphia, restaurant review volume fell by 51.7% from 2019 to 2020, while the average rating rose by 0.03 stars. This finding illustrates why we report the number of observations alongside each rating.

### Changes since Phase I

We retained the seven-table design and turned the four proposed queries into reproducible reports. We added explicit filters, paired SQL variants, automated checks and exports. Query 6 focuses on restaurants and Query 7 on Philadelphia.

### Guide to the results

| Query | Question | Rows | Full results |
| --- | --- | --- | --- |
| Q5 | Market opportunities | 100 | results/q5.csv |
| Q6 | Restaurant satisfaction | 84 | results/q6.csv |
| Q7 | Philadelphia activity | 38 | results/q7.csv |
| Q8 | Business quality | 100 | results/q8.csv |

The main text presents selected rows. Appendix A shows all 322 rows in Workbench, together with source validation and the execution plan. File paths are relative to business_intelligence/.

## 2. Database and Data Preparation

Phase I organized the Yelp Academic Dataset into seven MySQL tables. Our analysis uses three of them. The business table supplies names and locations, the review table contains individual ratings and dates, and business_category associates each business with one or more categories. All three tables share business_id. We retained the Phase I schema and added no permanent tables or indexes.

The original import scripts, import business and Import Review, loaded the business and review records from Yelp JSON files. The script build_business_category_from_csv.py used a category vocabulary to construct the business-category associations. We ran the analysis on the existing database without reloading the data.

### Table 1. Source validation

| Check | Observed value |
| --- | --- |
| Business profiles | 150,346 |
| Business-category pairs | 663,357 |
| Reviews | 6,990,247 |
| Category links missing a business | 0 |
| Reviews missing a business | 0 |
| Invalid star ratings | 0 |
| Undated reviews | 0 |

The database contained 150,346 businesses, 663,357 category associations and 6,990,247 reviews dated February 16, 2005 through January 19, 2022. All reviews had dates and ratings between one and five stars. Every business identifier in the review and category tables matched a business record.

We calculated review counts from individual records. For example, the profile for Buendia Breakfast & Lunch Cafe listed 22 reviews, while the review table contained 23. Using the same records for counts and averages keeps the two measures consistent. The reason for the discrepancy remains unknown.

### Test environment

We tested on a Mac17,8 with an Apple M5 Pro, 48 GiB of memory and macOS 26.6.2. The MySQL client and server reported version 26.10.0. We used Python 3.14.10. The SQL targets MySQL 8.0, but we have not tested it separately on that version.

## 3. Business Performance and Market Opportunities (Query 5)

Which businesses outperform local peers despite lower review volume?

### Method

We defined a market as a city and category pair. To limit the influence of very small samples, we required at least 20 reviews per business. Across the database, 63,487 businesses met this threshold. We calculated the average rating and review count for each business before joining its categories. This order preserves the original review count when a business belongs to several categories.

Within each market, PERCENT_RANK ordered businesses by average rating and then by review count, both in descending order. We classified a business in the top group when its relative rank was at most 0.10. Ties can place more than 10% of businesses in this group.

We gave each eligible business equal weight when calculating its market’s mean rating. We then gave each market equal weight in the overall benchmarks. We flagged markets with above-average review volume and below-average ratings. Within each market, we also identified businesses with higher ratings and fewer reviews than the local averages.

### SQL excerpt  ·  sql/01_business_performance.sql

```sql
PERCENT_RANK() OVER (
    PARTITION BY bs.city, bs.category
    ORDER BY
        bs.avg_rating DESC,
        bs.review_count DESC
) AS performance_rank
```

### Table 2. First five candidates across city and category markets

| Business | City | Category | Reviews | Stars | Market mean |
| --- | --- | --- | --- | --- | --- |
| Buendia Breakfast & Lunch Cafe | Tucson | Restaurants | 23 | 5.00 | 3.53 |
| The Black Cat Tavern On 12th | Philadelphia | Nightlife | 42 | 4.86 | 3.60 |
| Petite Street | Reno | Restaurants | 37 | 5.00 | 3.60 |
| Bad Brother | Philadelphia | American (Traditional) | 97 | 4.80 | 3.44 |
| Peachtree Grill | Nashville | American (Traditional) | 71 | 4.89 | 3.54 |

### Findings and interpretation

After computing the benchmarks, we limited the display to markets with at least 1,000 eligible reviews. The first 100 results covered 100 markets and 93 distinct businesses. In Tucson, Buendia Breakfast & Lunch Cafe averaged 5.00 stars across 23 reviews. The average eligible restaurant earned 3.53 stars. The cafe merits further investigation, although 23 reviews provide limited evidence about its long-term performance.

Full output in results/q5.csv and Appendix A, Figure 2.

## 4. Customer Satisfaction and Rating Trends (Query 6)

Where are negative ratings most common, and how have ratings changed?

### Method

We classified one- and two-star reviews as negative. We divided each restaurant’s total negative reviews by its total reviews, giving each review equal weight regardless of year. We retained the 20-review minimum and used RANK to identify the ten highest negative-share ranks. Ties produced 11 locations and 84 annual observations. Ratings declined in 22 observations relative to the previous observed year.

### SQL excerpt  ·  sql/02_customer_satisfaction.sql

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

### Table 3. Annual ratings for one McDonald’s location, tied for rank 1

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

Full output in results/q6.csv and Appendix A, Figure 3.

## 5. Multidimensional Business Analysis (Query 7)

How did Philadelphia’s ratings and review activity vary by category and year?

### Method

We compared Food and Restaurants in Philadelphia by calendar year. The query grouped dated reviews by city, category and year. WITH ROLLUP generated subtotals, and GROUPING identified the rows that combined all years within a category. We divided the sum of ratings by the number of reviews so that years with few reviews had proportionately less influence. The query returned 38 rows, including two all-years subtotals.

### SQL excerpt  ·  sql/03_multidimensional_analysis.sql

```sql
SELECT city, category,
       IF(GROUPING(yr), 'All Years', CAST(yr AS CHAR)) AS review_year,
       ROUND(SUM(points) / SUM(n), 2) AS avg_rating,
       SUM(n) AS review_count
FROM markets
GROUP BY city, category, yr WITH ROLLUP
HAVING GROUPING(city) = 0 AND GROUPING(category) = 0
```

### Table 4. Philadelphia, selected years and full-period subtotals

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

Full output in results/q7.csv and Appendix A, Figure 4.

## 6. Business Quality Scoring (Query 8)

How does review volume affect the ranking of highly rated businesses?

### Method

The quality score combines average rating, review volume and rating consistency. We included businesses with at least 20 reviews, including those without a category. We assigned 60% of the score to mean rating, 20% to volume and 20% to consistency. These weights express our preference for customer satisfaction and remain open to evaluation.

We converted the mean rating to a scale from zero to one by subtracting one and dividing by four. For volume, we took the natural logarithm of one plus the review count and divided it by the largest such value among eligible businesses. The logarithm reduces the influence of unusually high counts. For consistency, we subtracted half the population standard deviation from one. A rating scale from one to five has a maximum population standard deviation of two.

### SQL excerpt  ·  sql/04_business_quality_scoring.sql

```sql
ROUND(
    0.6 * rating_score +
    0.2 * volume_score +
    0.2 * consistency_score,
    4
) AS quality_score
```

### Table 5. Top five businesses by composite quality score

| Business | City | Stars | Reviews | Std. dev. | Score |
| --- | --- | --- | --- | --- | --- |
| Sustainable Wine Tours | Santa Barbara | 4.98 | 365 | 0.23 | 0.9062 |
| Walls Jewelry Repairing | Nashville | 5.00 | 114 | 0 | 0.9061 |
| ella & louie flowers | Santa Barbara | 5.00 | 104 | 0 | 0.9041 |
| Drink & Learn | New Orleans | 5.00 | 90 | 0 | 0.9009 |
| Steves iPhone Repair | Cherry Hill | 5.00 | 78 | 0 | 0.8977 |

### Findings and interpretation

Among the 100 highest scores, Sustainable Wine Tours ranked first at 0.9062 with 365 reviews and a mean of 4.98. Walls Jewelry Repairing ranked second at 0.9061 with 114 reviews and a perfect mean of 5.00. The first business’s greater volume offset its lower mean and higher variation. A difference of 0.0001 warrants testing alternative weights before drawing a firm conclusion.

Full output in results/q8.csv and Appendix A, Figure 5.

## 7. Query Optimization and Validation

We inspected existing indexes and compared two SQL implementations of each query. The review index on business_id and date supports counts by business but lacks the stars column. For broad rating scans, both versions excluded this index from the optimizer’s choices. We used EXPLAIN to inspect query plans and EXPLAIN ANALYZE to verify the count of eligible businesses.

### Table 6. Paired execution times in seconds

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

The largest observed saving was 85.113 seconds for Q5. Q7 illustrates why early aggregation should be tested for each filter. The timing log in results/timings.csv covers the command-line runs. Workbench screenshots record separate executions. Figure 6 shows the eligibility diagnostic, which returned 63,487 businesses.

## 8. Reproduction and Conclusions

From the business_intelligence directory, run python3 scripts/export_results.py --benchmark with the local MySQL login described in README.md. Run python3 scripts/validate.py to check saved results. The results directory contains the CSV files, timings and query plans. The screenshots directory contains the Workbench evidence.

### Project strengths

1. Business-level counts remain stable when one business has multiple categories.

2. Annual sample sizes and previous observation years expose sparse data and gaps.

3. The paired queries and CSV checks make the reported comparisons reproducible without changing the database.

### Limitations and future work

1. Review activity is only a proxy for demand. Compare it with independent traffic or sales measures.

2. Separate cities by state and use complete calendar years to improve comparability.

3. Test alternative weights and annual sample thresholds against later reviews.

4. Repeat the benchmarks and compare uncapped outputs on a dedicated MySQL 8.0 installation.

### Conclusion

The Tucson and Philadelphia results show why volume belongs alongside ratings. A perfect mean based on 23 reviews carries uncertainty, while a citywide mean can remain nearly unchanged even as participation falls by half.

## 9. Data and Code Attribution

Yelp Academic Dataset, https://www.kaggle.com/datasets/yelp-dataset/yelp-dataset/data. We adapted our Phase I SQL and analytics queries Q5 through Q8. Codex assisted with SQL adaptation, testing, benchmarking and report preparation.

## Appendix A. Figure 1. Source validation

![Source validation](../screenshots/01_validation.png)

Full Workbench window.

## Appendix A. Figure 2. Business Performance and Market Opportunities (Query 5)

![Business Performance and Market Opportunities (Query 5)](../screenshots/02_q5.png)

Joined Workbench screenshots, 100 rows. See screenshots/Workbench.pdf for individual captures. The CSV preserves values shortened by the grid.

## Appendix A. Figure 3. Customer Satisfaction and Rating Trends (Query 6)

![Customer Satisfaction and Rating Trends (Query 6)](../screenshots/03_q6.png)

Joined Workbench screenshots, 84 rows. See screenshots/Workbench.pdf for individual captures. The CSV preserves values shortened by the grid.

## Appendix A. Figure 4. Multidimensional Business Analysis (Query 7)

![Multidimensional Business Analysis (Query 7)](../screenshots/04_q7.png)

Joined Workbench screenshots, 38 rows. See screenshots/Workbench.pdf for individual captures. The CSV preserves values shortened by the grid.

## Appendix A. Figure 5. Business Quality Scoring (Query 8)

![Business Quality Scoring (Query 8)](../screenshots/05_q8.png)

Joined Workbench screenshots, 100 rows. See screenshots/Workbench.pdf for individual captures. The CSV preserves values shortened by the grid.

## Appendix A. Figure 6. EXPLAIN ANALYZE for the review-count threshold

![EXPLAIN ANALYZE for the review-count threshold](../screenshots/06_optimization.png)

Full Workbench window.
