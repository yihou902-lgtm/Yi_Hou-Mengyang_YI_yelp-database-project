# Yelp business intelligence · Phase II

## Project Overview

This module turns Yelp review histories into four report tables for the minor specialization. It adapts the repository's full-population queries in `../phase1_representative_queries.sql` and the designs in `../pr1.md`. It operates on the existing database independently of personalized recommendations.

## Database Requirements

Use MySQL 8.0.18+ for window functions, GROUPING and EXPLAIN ANALYZE. Local testing used the version in [validation.csv](results/validation.csv). An 8.0 server has not been independently tested. Use Python 3.10+ and the Oracle MySQL CLI named `mysql` on PATH or in `/usr/local/mysql/bin`. No pip packages are required. A login with SELECT access suffices.

The queries assume the actual project index `idx_review_business_date(business_id, date)`. Check [indexes.csv](results/indexes.csv) against your installation. If that key is absent, remove its IGNORE INDEX clauses in both variants and validation before running. Do not rebuild the database.

## Dataset Description

The repository uses the [Yelp Academic Dataset on Kaggle](https://www.kaggle.com/datasets/yelp-dataset/yelp-dataset/data). These reports read three relations.

| Relation | Required columns | Grain |
|---|---|---|
| business | business_id, name, city | One profile per business |
| review | review_id, business_id, stars, date | One 1–5 star observation per review |
| business_category | business_id, category | Unique business and category pair |

Counts come from actual reviews. Undated observations contribute to lifetime metrics but have no trend year. See the root import scripts and `Create database1` for ingestion and original DDL.

## File Structure

- `sql/00_data_validation.sql` checks volume, dates, invalid stars and missing business references.
- `sql/01_*.sql` through `04_*.sql` produce Q5–Q8. The matching files in `sql/baseline/` preserve comparison versions.
- `sql/05_query_optimization.sql` inventories keys and demonstrates plan inspection. `sql/run_all.sql` runs validation and all four reports.
- `scripts/export_results.py` runs queries and exports evidence. `scripts/validate.py` rechecks saved rows and renders tables.
- `results/` contains generated outputs. `screenshots/` is reserved for optional captures. `report/phase2_bi_report.md` is the writeup draft.

## SQL Query Descriptions

| Query | Default scope and controls | Interpretation |
|---|---|---|
| Q5 | At least 20 reviews per business, non-null city, at least 1,000 reviews per displayed market, limit 100 | Lower PERCENT_RANK is better. Opportunity, top band and underrecognition flags take priority in that order. |
| Q6 | Restaurants, at least 20 lifetime reviews, negative rank ≤ 10, limit 500 annual rows | One or two stars count as negative. RANK preserves ties. LAG compares observed years and the first decline flag is zero. |
| Q7 | Philadelphia, Restaurants and Food, limit 200 | Annual counts plus weighted All Years totals within each category. |
| Q8 | At least 20 reviews, limit 100 | Scores use a 60% rating, 20% log volume and 20% consistency mix. Higher is better. |

Change the literals in WHERE, HAVING and LIMIT in both copies to customize a comparison. Keep the corresponding bounds, headings and year selection in `validate.py` aligned. Increase the cap to keep complete histories and subtotals when widening the scope. See the Phase I SQL for the original query designs.

## Installation and Execution Instructions

Run from the repository root. Reuse the existing yelp login path. If necessary, create a local profile once with `mysql_config_editor set --login-path=yelp --host=localhost --user=YOUR_USER --password` and enter the password at the prompt. Keep credentials outside the repository.

```sh
cd business_intelligence
export PATH="/usr/local/mysql/bin:$PATH"
python3 scripts/export_results.py --benchmark
python3 scripts/validate.py
```

Override `BI_LOGIN` or `DB_NAME` for a different login path or database. Omit `--benchmark` for optimized reports only. Each run replaces matching CSVs and tables. Use a stable dataset because each statement runs in a separate read-only transaction. Check the exit status before using any files from a run. New files are staged until all checks pass. Prior outputs for skipped modes remain in place.

Run these commands from business_intelligence/. The local MySQL client needs --commands=ON for the SOURCE statements in run_all.sql. Omit that option on older clients where SOURCE is already enabled and the option is unavailable.

```sh
mysql --login-path=yelp --commands=ON yelp_project --table < sql/run_all.sql
mysql --login-path=yelp yelp_project < sql/05_query_optimization.sql
python3 scripts/export_results.py --benchmark --analyze
```

## Query Optimization

The review index lacks stars. Both versions suppress that key for broad rating scans to avoid secondary-index lookups for every rating. The hint is specific to this schema. Inspect actual plans after changing filters. Q5 moves profile lookups after aggregation. Both variants expand categories after grouping. Q6 reuses business-year negative counts to avoid a second review scan. Q7 uses a direct rollup for the selected city and categories. It avoids materializing business-year aggregates. Q8 defers profile retrieval until after aggregation and normalization.

The runner executes the candidate first and then its reference. In the archived Q7 test the direct rollup ran second and became the default after the comparison. It checks exact ordered field equality for the returned rows. Timings include CLI startup, connection, query and XML transfer, excluding plan capture and Python validation. A single pair is sensitive to cache state and concurrent load. EXPLAIN estimates work. Adding `--analyze` executes each statement again for instrumented plans and can take several minutes.

## Output Description

Start with [formatted tables](results/tables.md). Each q-number CSV stores the complete bounded result, with blank fields for SQL NULL. Plan CSVs identify the query and variant. [Timings](results/timings.csv) record seconds, row counts and comparison status in benchmark mode. The offline checks cover rank bounds, trend links, subtotal counts and weighted means allowing for rounding, and score ordering and uniqueness. Investigate any exception before submission.

## Limitations and Future Improvements

City names can merge states. A business can contribute to multiple categories. Closed businesses are included. The last year is incomplete. Small markets and ties can inflate the top band. Review activity is a proxy for visibility. Validate with state-aware markets, minimum annual sample sizes and repeated benchmark runs before relying on these rankings for decisions.
