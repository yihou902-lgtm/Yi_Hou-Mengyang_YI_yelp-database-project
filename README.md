# Yelp Business Intelligence and Personalized Recommendation System

Database course project by Yi Hou and Mengyang Yi. The project uses the Yelp Academic Dataset with MySQL 8.0 to support personalized business recommendations and business-intelligence analysis.

## Data Source

The data is sourced from the [Yelp Dataset on Kaggle](https://www.kaggle.com/datasets/yelp-dataset/yelp-dataset/data). The project uses these source files:

- `yelp_academic_dataset_business.json`
- `yelp_academic_dataset_user.json`
- `yelp_academic_dataset_review.json`
- `yelp_academic_dataset_checkin.json`

## Database Schema

The `yelp_project` database contains seven tables:

| Table | Purpose |
|---|---|
| `business` | Business profiles, locations, ratings, categories, and operating details. |
| `user` | User profiles, activity statistics, and friendship source data. |
| `review` | User ratings, review text, and review timestamps. |
| `business_category` | Normalized business-to-category relationship. |
| `user_friend` | Normalized user friendship relationship. |
| `checkin` | Check-in timestamps for each business. |
| `recommendation` | Generated recommendation scores, algorithms, and ranks. |

