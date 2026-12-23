# Running the recommendation demo

## View results without a database
Extract the ZIP first. Open recommendation/results/demo.html in a browser. Expand any business to inspect the ratings and similarity weights. The second list shows Philadelphia restaurants. For the four business reports, open business_intelligence/results/tables.md or the q5.csv through q8.csv files in the same folder.

## Create a separate sample
Use Python 3.10+ and MySQL 8.0.21+ with permission to create a database. We tested with MySQL 26.10.0. Start in the extracted project folder. On Windows, use py in place of python3. The loader reads the business file and the first 300,000 reviews from archive/. It stops if yi_yelp_sample already exists. Reuse a completed sample by skipping the loader.
    python3 -m pip install -r recommendation/requirements.txt
    python3 recommendation/load_sample.py --check
    python3 recommendation/load_sample.py
The expected counts are 300,000 reviews, 201,703 users and 12,451 businesses. The default login is root on localhost, port 3306. Set MYSQL_USER, MYSQL_HOST or MYSQL_PORT as needed. Enter the password at the prompt.

## Start the local application
Select the sample in the same terminal. Use the first line on macOS or Linux, or the second in Windows PowerShell. Then run the application.
    export MYSQL_DATABASE=yi_yelp_sample
    $env:MYSQL_DATABASE = "yi_yelp_sample"
    python3 recommendation/app.py
Open the printed address, usually http://127.0.0.1:8765/. Click Find picks with the prefilled ID. Try Philadelphia and Restaurants together. Expand the first row to inspect its supporters. Replace saved list overwrites this user's previous list for this algorithm, even if the new list is empty. Stop the server with Ctrl+C.

## Check the sample
Use the same sample setting. The verification script exercises writes on the disposable sample. Evaluation writes a fresh set of files to exports/.
    python3 recommendation/verify.py
    python3 recommendation/evaluation.py --size 100 --out exports

# Full import and business reports

## Load a fresh database
The full import is optional for the recommendation demo. Start from the extracted project root. Run Create database1 as SQL in MySQL Workbench on a fresh local instance. The first three importers use root on localhost and the yelp_project schema. Check the four JSON files, then run the commands in order.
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
