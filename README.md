# Yelp Business Intelligence and Personalized Recommendation System

Database course project by Yi Hou and Mengyang Yi. The project uses the Yelp Academic Dataset with MySQL 8.0 to support personalized business recommendations and business-intelligence analysis.

## Start here

Open the [final report](Yi%20Hou%20Mengyang%20Yi.pdf), [offline recommendation demo](recommendation/exports/demo.html) or [five screenshots](recommendation/exports/screenshots/) without a database. Download the HTML file and open it locally to expand the ratings behind a prediction.

The live check on MySQL 26.7.0 matched the archived counts of 6,990,247 reviews, 150,346 businesses and 663,357 category links. The demonstration user had 2,199 reviewed businesses and 21,441 neighbors. The ten business IDs matched [the ranking](recommendation/exports/top10.csv) in order. All 322 BI rows matched the 26.10.0 benchmark by value and position.

The report identifies the [100-user batch experiment](recommendation/exports/previous_numpy_run/metrics.csv) separately. A fresh run of the current SQL evaluator remains outstanding.

Run [recommendations](recommendation/README.md) on the cleaned `yelp_project` database. Open [BI tables](business_intelligence/results/tables.md) offline. See [the user guide](USER_GUIDE.md) for the demo, full import, staging steps and benchmark. [Sources and disclosures](SOURCES.md) covers data, software and AI assistance. The annotated schema is in [Create database1](Create%20database1).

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

## Portable data import

Use Python 3.10+ and MySQL 8.0.21+ or a compatible newer server. Run the examples from the project root. On Windows use `py` if `python` is unavailable. On macOS or Linux use `python3` if needed.

1. Extract the four JSON files listed above directly into `archive/` beside this README. Keep the standard filenames. Keep `yelp_paths.py` in the project root.
2. Check the files and install the Python dependency.

```sh
python yelp_paths.py
python -m pip install -r recommendation/requirements.txt
```

The path check works without MySQL. It checks that each file is readable and nonempty. Each JSON loader also supports `--check` to check only its own inputs before login.

### Using a different folder

The default folder is relative to this project, even when you launch a script from another directory. To keep the downloaded files elsewhere, set `YELP_DATA_DIR` once in the terminal you will use for imports.

**Windows PowerShell**

```powershell
$env:YELP_DATA_DIR = 'D:\Yelp Data'
py yelp_paths.py
```

**macOS or Linux**

```sh
export YELP_DATA_DIR="$HOME/Downloads/Yelp Data"
python3 yelp_paths.py
```

For one command, `--data-dir` overrides the environment variable. Relative arguments are resolved from your current working directory. Each single-file loader also accepts `--file` for a renamed JSON file, overriding both directory settings.

```sh
python "Import Review" --data-dir "../Yelp Data" --check
python import_checkin.py --file "../Yelp Data/checkins.json" --check
```

### Choose a database

For the [recommendation demo](recommendation/README.md), run `python3 recommendation/load_sample.py --check` against your populated MySQL database, then start `python3 recommendation/app.py`. Both default to `yelp_project`.

For the full dataset, first run the SQL in `Create database1` on a fresh local MySQL server using Workbench or the MySQL client. The full import uses `yelp_project` and defaults to local MySQL root. Run the following in order, entering your MySQL password when prompted.

```sh
python "import business"
python "import User"
python "Import Review"
python import_checkin.py
python build_business_category_from_csv.py
python build_user_friend.py
```

Review progress and errors are written to `.import_state/` in the project root. Leave that folder out of submissions. The old checkpoint under `archive/` is ignored. Rerunning the same review import resumes from the last committed batch when the source and database match and the review table is populated. To rescan from the start after fixing missing references, move the progress JSON out of `.import_state/` with the importer stopped.

The category builder reads the included `yelp_official_categories.csv` beside the script. If it reports unverified labels, inspect its audit before promoting the staging table. The friendship builder always leaves results in `user_friend_staging` for review. Both write audit CSVs beside their scripts. Allow several GB of free space for the friendship audit.
