# Mengyang Yi | Personalized recommendations

Open the [offline demo](exports/demo.html) after downloading it, or see the [screenshots](exports/screenshots/) and [final report](../Yi%20Hou%20Mengyang%20Yi.pdf). Live commands use the same cleaned `yelp_project` tables as BI. The files under `results/`, `Phase2_Mengyang_Yi.md` and `output/pdf/` document an earlier 300,000-review experiment.

## Reading the example

The demonstration user reviewed 2,199 distinct businesses and shared at least three with each of 21,441 eligible neighbors. All 187 votes behind the [top ten](exports/top10.csv) were five stars. The first two businesses tied with 27 supporters each, so business ID determined their order. Expand a row to inspect its [ratings and weights](exports/explanations.csv). The second list restricts results to Philadelphia restaurants and starts with Fresh Donuts.

The live check reproduced the ten IDs in order and passed `verify.py`. Allow about one to two minutes per search on the tested machine.

## Run from the project root

Requires Python 3.10+ and MySQL 8.0.21+ with the team schema. The live queries use review, business and business_category. Saving also uses user and recommendation. Check that the business categories and reviews are populated. The annotated recommendation_ddl.sql is a reference for the existing table. Do not recreate it on a populated database.

```sh
cd recommendation
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
export MYSQL_USER=root MYSQL_DATABASE=yelp_project
python3 app.py
```

The application prompts for the password in the terminal. Optional variables are MYSQL_HOST (localhost), MYSQL_PORT (3306), MYSQL_SOCKET and MYSQL_PASSWORD. Keep credentials out of source files. Open the URL printed by the app (normally http://127.0.0.1:8765/, with automatic fallback if occupied) and press Ctrl+C to stop the server. This interface uses Python's built-in HTTP server for local demonstrations.

1. Use the prefilled user ID `_BcWyKQL16ndpBdggh2kNA` or paste an existing ID.
2. Choose **Find picks** with blank filters, then try Philadelphia, Restaurants or both. Filters match full names. Expand a row, Similar users or Review history.
3. **Replace saved list** recomputes the displayed selection and replaces the user's previous yi_user_cosine_v1 rows, including when the new list is empty. Browsing alone never writes. Different filters share the same latest snapshot. To inspect it in MySQL, run

```sql
SELECT rank_position, business_id, ROUND(5*recommendation_score,2) AS stars, created_at
FROM recommendation
WHERE user_id='_BcWyKQL16ndpBdggh2kNA' AND algorithm='yi_user_cosine_v1'
ORDER BY rank_position;
```

For a new evaluation run `python3 evaluation.py --size 100 --out exports/sql_run`. Use --user to change the example user. The cohort is chosen separately. Empty predicted cells indicate insufficient support. The full database can take longer and produce different results. The named SQL sections are parameterized by recommender.py and evaluation.py and should be executed through Python.

## Preview live recommendations

From this directory, run the following commands against the existing MySQL database. Both commands are read-only. No Yelp JSON files or separate sample database are needed.

```sh
python3 load_sample.py --check
python3 load_sample.py --user _BcWyKQL16ndpBdggh2kNA
```

The check compares the three table counts with the BI validation CSV (6,990,247 reviews, 150,346 businesses and 663,357 category links). Matching counts alone cannot verify individual records. Omit `--user` to preview the default demo user.

Run `python3 verify.py` for read-only ranking and filter checks. Run `python3 app.py --export` to create `exports/demo.html`. Evaluation size controls the test cohort only. Similarity and scoring use all eligible reviews in the cleaned database.

For each test user, MySQL computes neighbors and scores using the same queries as the live application. Python records the held-out predictions and summarizes coverage and error. The archived [trials](exports/previous_numpy_run/trials.csv) and [metrics](exports/previous_numpy_run/metrics.csv) came from a separate NumPy run on the cleaned database. All 100 users received ten results. The hidden business received a prediction in 94 cases, with mean absolute error of 0.659 stars on those cases. A scored business may fall outside the top ten. A new 100-user run of the SQL evaluator is still pending.
