# Mengyang Yi | Personalized recommendations

Open **results/demo.html** locally for a ready-to-view example. Expand a business to see the neighbors, weights and ratings. The second list applies both filters. The offline file contains fixed results. For other users and saving, run the MySQL application.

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

For a new evaluation run `python3 evaluation.py --size 100 --out exports`. Use --user to change the example user. The cohort is chosen separately. Empty predicted cells indicate insufficient support. The full database can take longer and produce different results. The named SQL sections are parameterized by recommender.py and evaluation.py and should be executed through Python.

## Reproduce the included sample

Use a local MySQL account with CREATE DATABASE permission. Keep **Create database1** and **yelp_paths.py** in the project root. Place the original Yelp business and review JSON files under **../archive/** or set **YELP_DATA_DIR**. You can also run `python3 load_sample.py --data-dir "/path/to/Yelp Data"`. Add `--check` to test paths without creating a database. The importer creates a new database and stops if that name already exists. It populates the fields needed by this module, including user IDs from reviews. No profile or review text is required.

```sh
python3 load_sample.py
export MYSQL_DATABASE=yi_yelp_sample
python3 verify.py
python3 evaluation.py --size 100 --out exports
python3 app.py --export
python3 app.py
```

Run verify.py only on the disposable sample. It temporarily removes one user-business pair and rolls back, then exercises snapshot replacement for the demo user. The --export option regenerates results/demo.html. The bundled CSVs provide the active cohort trials, aggregate metrics, example history, neighbors, top ten and individual votes. Keep Yelp data within the permitted course workflow.
