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


```sql
CREATE TABLE business (
    business_id VARCHAR(32) NOT NULL,
    ...
);
```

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

### Minor Specialization: Advanced SQL and Business Intelligence Analytics

Our minor specialization focuses on applying advanced SQL techniques to business intelligence analysis using the Yelp Open Dataset.

**Technical Approach**

We plan to use MySQL 8.0 to implement complex analytical queries involving multiple tables, including `business`, `review`, `business_category`, and `review_sentiment`.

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
