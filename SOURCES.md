# Code and data sources

## Work for this course
Yi Hou and Mengyang Yi developed the Yelp database project for EN.601.615. The Phase II system builds on the team's Phase I design, schema and representative SQL for the same course. The recommendation module implements similarity queries, candidate scoring, explanations, snapshot storage and evaluation. The business intelligence module adapts Q5 through Q8 and compares each query with a baseline.

## Prior work and outside code
The team reports no additional code borrowed from other authors or reused from other courses, prior research or employment. The Phase I appendix preserves the original proposal. The current schema and execution instructions take precedence where the implementation changed.

## Software and AI assistance
The project uses MySQL Server, the MySQL client and Workbench, MySQL Connector/Python and the Python standard library. The local interface uses Python's HTTP server. These dependencies are external software.
OpenAI Codex assisted with recommendation code, SQL adaptation, import paths, testing, benchmarking, result checks, screenshots, schema annotations, documentation and preparation of the submission. The module reports describe the assistance used for each component.

## Data and preprocessing
The team obtained the Yelp Academic Dataset through Kaggle. The archive includes business, user, review and check-in JSON files and the accompanying Yelp Dataset Terms of Use. The category builder uses the included yelp_official_categories.csv vocabulary. It flags unmatched labels for inspection.
    https://www.kaggle.com/datasets/yelp-dataset/yelp-dataset/data
    archive/Dataset_User_Agreement.pdf
The raw review file has 6,990,280 records. The stored BI run includes 6,990,247 reviews. The 33-record difference matches the number of entries in archive/review_unmatched_20261222.csv. Recommendations and BI use the same cleaned yelp_project tables. The current demo and screenshots are in recommendation/exports/. The separate historical batch evaluation used NumPy. Its per-user results are in recommendation/exports/previous_numpy_run/. The archived recommendation/results/ files came from an earlier 300,000-review experiment.

## Schema reference
Create database1 contains the executable DDL for seven tables. The comments give an illustrative value for each of the 58 columns. The schema appendix reproduces these definitions. The examples describe field formats and do not insert data.
