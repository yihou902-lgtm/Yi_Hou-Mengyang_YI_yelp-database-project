# Running the recommendation demo

## View results without a database
Open [the included demo](recommendation/exports/demo.html) in a browser. No database is needed to view it. To refresh it from the cleaned database, run `python3 recommendation/app.py --export`. Expand any business to inspect the ratings and similarity weights. The second list shows Philadelphia restaurants. For the four business reports, open business_intelligence/results/tables.md or the q5.csv through q8.csv files in the same folder.

## Connect to the existing database
Use Python 3.10+ and MySQL 8.0.21+ with populated review, business and business_category tables. The default connection is root on localhost, port 3306, database yelp_project. Override MYSQL_USER, MYSQL_HOST, MYSQL_PORT as needed. Keep MYSQL_DATABASE set to yelp_project. Enter the password when prompted. On Windows, use py in place of python3.

    python3 -m pip install -r recommendation/requirements.txt
    python3 recommendation/load_sample.py --check
    python3 recommendation/load_sample.py
    python3 recommendation/verify.py

The first script invocation compares source row counts with the recorded BI snapshot. The second previews live recommendations. The final check tests filters, scoring, exclusion and cold start. All three commands are read-only.

## Start the local application

    python3 recommendation/app.py

Open the printed address, usually http://127.0.0.1:8765/. Click Find picks with the prefilled ID. Try Philadelphia and Restaurants together. Expand the first row to inspect its supporters. Replace saved list overwrites this user's previous list for this algorithm, even if the new list is empty. Stop the server with Ctrl+C.

## Evaluate recommendations
The SQL evaluator reads yelp_project. This command writes fresh results to recommendation/exports/sql_run/. The earlier NumPy results are archived separately in recommendation/exports/previous_numpy_run/. The size controls the number of test users. Each prediction uses the full cleaned history except for the held-out business of the test user.

    python3 recommendation/evaluation.py --size 100 --out recommendation/exports/sql_run

# Full import and business reports

## Load a fresh database
Skip the import if the cleaned yelp_project database is already populated. Start from the extracted project root. Run Create database1 as SQL in MySQL Workbench on a fresh local instance. The first three importers use root on localhost and the yelp_project schema. Check the four JSON files, then run the commands in order.
    python3 yelp_paths.py
    python3 "import business"
    python3 "import User"
    python3 "Import Review"
    python3 import_checkin.py
    python3 build_business_category_from_csv.py
    python3 build_user_friend.py
Set YELP_DATA_DIR if the JSON files are outside archive/. The category vocabulary stays beside its script. Review import checkpoints are local to .import_state/. The full import can take hours. Allow space for MySQL and several GB of friendship audit records.

## Inspect staged data
If category labels need review, inspect business_category_unverified.csv and business_category_csv_staging. The friendship script leaves user_friend_staging for review. On a fresh database only, after checking the staged rows, run the applicable statement below for each empty destination. Skip any table already populated. Keep the backups until verification is complete.
    RENAME TABLE business_category TO business_category_empty,
      business_category_csv_staging TO business_category;
    RENAME TABLE user_friend TO user_friend_empty,
      user_friend_staging TO user_friend;
The BI reports require business, review and business_category. Check results/validation.csv in the BI folder against the archived counts of 150,346 businesses, 6,990,247 reviews and 663,357 category links.

## Run Q5 through Q8
Put the MySQL client on PATH. Replace YOUR_USER with an account that can read yelp_project. The benchmark replaces matching exports, so run it in a working copy. To check the archived results offline, enter business_intelligence and run only the last command.
    mysql_config_editor set --login-path=yelp --host=localhost --user=YOUR_USER --password
    cd business_intelligence
    python3 scripts/export_results.py --benchmark
    python3 scripts/validate.py
Check results/timings.csv for four ordered matches. The original reports contain 100, 84, 38 and 100 rows respectively. See README.md in each module for settings and limitations.
