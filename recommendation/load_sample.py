"""Check the existing Yelp database and preview recommendations without writes."""
import argparse
import csv
from pathlib import Path

from mysql.connector import Error

from database import connect
from recommender import DEMO, recommend


def load(uid=DEMO, check_only=False):
    with connect() as db:
        db.start_transaction(readonly=True)
        print(f"Connected to {db.database}")
        with db.cursor() as cur:
            for table, columns in (
                ("review", "user_id, business_id, stars, date"),
                ("business", "business_id, name, city, state, stars"),
                ("business_category", "business_id, category"),
            ):
                cur.execute(f"SELECT {columns} FROM {table} LIMIT 1")
                if cur.fetchone() is None:
                    raise SystemExit(f"{db.database}.{table} is empty")
                print(f"{table}: OK")
            if check_only:
                baseline = Path(__file__).resolve().parents[1] / 'business_intelligence/results/validation.csv'
                with baseline.open(encoding='utf8') as f:
                    reference = next(csv.DictReader(f))
                for table, key in [('business', 'businesses'), ('business_category', 'category_links'),
                                   ('review', 'reviews')]:
                    cur.execute(f"SELECT COUNT(*) FROM {table}")
                    count = cur.fetchone()[0]
                    expected = int(reference[key])
                    print(f"{table}: {count:,} rows (BI validation: {expected:,})")
                    if count != expected:
                        raise SystemExit(f"{table} differs from the cleaned BI snapshot")
                return

        _, items, _ = recommend(db, uid)
        print(f"Recommendations for {uid}")
        if not items:
            print("No recommendations. Try --user with an active reviewer ID.")
        for item in items:
            print(f"{item['position_no']}. {item['name']} ({item['city']}) "
                  f"{item['predicted']:.2f}/5")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check tables and compare counts with the BI snapshot")
    parser.add_argument("--user", default=DEMO, help="Yelp user ID for the preview")
    args = parser.parse_args()
    try:
        load(args.user, args.check)
    except Error as exc:
        raise SystemExit(f"MySQL error: {exc}") from exc
