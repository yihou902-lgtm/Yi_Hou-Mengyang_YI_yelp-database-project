# Explainable business recommendations

> **Data update.** The current recommendation code uses the cleaned yelp_project tables shared with BI. The recommendation figures, rankings, metrics and screenshots below document the earlier 300,000-review experiment. See recommendation/README.md for current commands.

## From review history to a ranked list

A Yelp user can enter an ID and optionally restrict results by city, category or both. The system ranks up to ten previously unreviewed businesses. Expanding a result shows every contributing reviewer, that reviewer's similarity to the target user and their rating of the business.

The database averages repeat ratings for each user-business pair. On the businesses that two users have both reviewed, it computes cosine similarity as sum(x*y) / sqrt(sum(x*x) * sum(y*y)). Neighbors must share at least three businesses and have positive similarity. Each candidate needs at least two distinct neighbors. The prediction is sum(similarity * rating) / sum(similarity). Including low ratings keeps negative feedback in the estimate.

MySQL common table expressions separate the shared reviews, votes and scores. JSON_TABLE passes the same neighbors shown in the interface into the scoring query. NOT EXISTS removes reviewed businesses. A category existence check prevents multiple category matches from duplicating votes. ROW_NUMBER ranks the filtered candidates by predicted stars, then by support count and business ID to resolve ties.

## A recommendation the user can inspect

The example user _BcWyKQL16ndpBdggh2kNA reviewed 142 distinct businesses and had 315 eligible neighbors. Fine Wine & Good Spirits - Premium Collection ranked first. All four supporters gave it five stars, with similarity weights of 0.9866, 0.9782, 0.9596 and 0.8797. The resulting prediction was 5.00 stars while the business-wide Yelp average was 4.00.

All ten unrestricted results tied at five stars. Restricting results to Philadelphia restaurants moved Heirloom Fine American Cookery from sixth to first. Cucina Zapata entered at rank eight with 4.86 stars. These results show why the interface displays support counts and individual ratings alongside each prediction.

## Database integration

The implementation retains the Phase I schema. A save operation locks the user's row and atomically replaces that user's previous yi_user_cosine_v1 list. It stores predicted stars divided by five to satisfy the 0-1 score constraint. Repeated searches leave stored results unchanged until the user saves. The local browser interface supports independent filters, history and explanations.

# Evaluation and reproducibility

## Data and test design

The sample loader read the first 300,000 reviews in file order from the Yelp Academic Dataset and joined the corresponding business records. It retained 201,703 user IDs and 12,451 businesses, split category strings and removed duplicate labels. The source files came from https://www.kaggle.com/datasets/yelp-dataset/yelp-dataset/data.

For each of the 100 users with the most distinct reviewed businesses, the test withheld the business with the latest review timestamp, breaking ties by business ID. All of that user's ratings for the business were excluded before neighbor selection. Other users' ratings remained available. The test checked the full candidate set before truncating the list to ten.

## Results on the active-user sample

All 100 users received at least one recommendation. The mean list length was 9.82, with 2,747 distinct eligible businesses across the cohort. Only 44 of the 100 held-out businesses had sufficient support for a prediction. On these 44 cases, mean absolute error was 0.715 stars. The remaining 56 were unscored and excluded from the error calculation.

User coverage measures whether any recommendation was available. The 44% holdout coverage measures whether the particular hidden business could be scored. Neither measure establishes that the hidden business ranked in the top ten. The test verified the exclusion logic by comparing one software holdout with a transaction that physically removed the same reviews and was then rolled back.

## Limitations and improvements

The file prefix and active-user cohort favor users with shared history. These metrics cannot establish coverage for new users or for the entire Yelp dataset. A few unanimous five-star votes can also dominate the ranking. Future work could shrink estimates toward a baseline when support is low, compare against a business-mean predictor and report hit rate at ten by activity level.

## Running the module

The sample ran on an Apple M5 with 24 GB RAM, macOS 27.2.1, Python 3.14.4, MySQL 26.10.0 and MySQL Connector/Python 26.10.0. Open results/demo.html for both ranked lists. For live use, follow README.md, run python3 app.py and visit http://127.0.0.1:8765/. Run python3 evaluation.py for new metrics. The query implementation is in recommendation_queries.sql and recommender.py. Results are documented in results/trials.csv and results/metrics.csv.

## Changes Since Phase I

Phase II keeps the seven Phase I tables. The preliminary SQL joined individual reviews, so repeat visits could inflate the number of shared businesses. The final query averages each reviewer’s ratings for a business before counting overlap. For the example user, 184 reviews become 142 distinct businesses.

The final system requires two distinct supporters per candidate. It uses support count and business ID to break ties, lets users apply either filter independently and saves a list only on request.

## Key Strengths

- **Traceable predictions.** Each result shows the ratings and similarity weights behind its score. A reader can recalculate the prediction from the individual votes.
- **Consistent filters.** MySQL applies city and category constraints before ranking. A business with multiple category labels still contributes only one vote per neighbor.
- **Reliable saves.** A single transaction replaces the selected user’s previous list for this algorithm. If a write fails, MySQL rolls back the change.
- **Repeatable evaluation.** The test hides all ratings for one business per user. It reports how often a prediction was possible alongside the error on those predictions.

## Outside Contributions

The sample uses business and review records from the Yelp Academic Dataset distributed through Kaggle. The application uses MySQL, MySQL Connector/Python and Python’s standard library. I used AI assistance to write code for the recommendation module. I also used OpenAI Codex to test the module, check the reported results, capture screenshots and help prepare this report.

## Application screenshots

![search](results/screenshots/01-search.jpg)

**Figure 1.** Enter a Yelp user ID. Leaving both filters blank searches across all cities and categories.

![ranking](results/screenshots/02-ranking.jpg)

**Figure 2.** All ten predictions tie at 5.00 stars. The first five businesses have four supporters each. Heirloom Fine American Cookery ranks sixth with three.

![explanation](results/screenshots/03-explanation.jpg)

**Figure 3.** Four neighbors gave the first business five stars. Their weights differ, but the weighted average is still 5.00.

![filter](results/screenshots/04-filter.jpg)

**Figure 4.** With Philadelphia and Restaurants selected, Heirloom moves from sixth to first. Its predicted rating stays at 5.00.

![saved](results/screenshots/05-saved.jpg)

**Figure 5.** MySQL confirmed ten saved recommendations. Reading the rows back by rank returned Heirloom first and Capofitto tenth at 4.67 stars.
