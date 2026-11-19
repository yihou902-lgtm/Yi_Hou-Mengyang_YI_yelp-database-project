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
