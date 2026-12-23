"""Load a reproducible review prefix into a NEW, separate MySQL database."""
import json
import sys
from itertools import islice
from pathlib import Path
from database import connect

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from yelp_paths import input_files

LIMIT = 300000


def records(path):
    with path.open(encoding='utf8') as f:
        yield from map(json.loads, f)


def insert(cur, table, fields, rows):
    sql = f"INSERT INTO {table} ({fields}) VALUES ({','.join(['%s'] * len(fields.split(',')))})"
    rows = iter(rows)
    while batch := list(islice(rows, 2000)):
        cur.executemany(sql, batch)


def load():
    files = input_files("business", "review")
    schema = (ROOT / 'Create database1').read_text(encoding="utf-8").split('USE yelp_project;', 1)[1]
    with connect(server_only=True) as db, db.cursor() as cur:
        cur.execute("CREATE DATABASE yi_yelp_sample CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        cur.execute("USE yi_yelp_sample")
        for statement in schema.split(';'):
            if statement.strip():
                cur.execute(statement)
        fields = 'review_id,user_id,business_id,stars,date'
        reviews = [tuple(r[k] for k in fields.split(',')) for r in islice(records(files['review']), LIMIT)]
        ids = {r[2] for r in reviews}
        users = sorted({r[1] for r in reviews})
        businesses = [b for b in records(files['business']) if b['business_id'] in ids]
        cols = 'business_id,name,city,state,stars,categories'
        insert(cur, 'business', cols, (tuple(b[k] for k in cols.split(',')) for b in businesses))
        insert(cur, '`user`', 'user_id', ((u,) for u in users))
        insert(cur, 'business_category', 'business_id,category',
               ((b['business_id'], c.strip()) for b in businesses
                for c in sorted(set(map(str.strip, (b['categories'] or '').split(',')))) if c))
        insert(cur, 'review', fields, reviews)
        db.commit()
        print(len(reviews), len(users), len(businesses))


if __name__ == '__main__':
    load()
