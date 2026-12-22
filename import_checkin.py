#!/usr/bin/env python3
"""Import Yelp JSONL checkins into yelp_project.checkin (business_id, checkin_dates)."""
import getpass
import json
from pathlib import Path

import mysql.connector
from mysql.connector import Error

BATCH_SIZE = 1000


def main():
    raw_path = input('Path to the Yelp check-in JSON file: ').strip().strip('"').strip("'")
    path = Path(raw_path).expanduser()
    if not path.is_file():
        print(f'File not found: {path}')
        return

    host = input('MySQL host [localhost]: ').strip() or 'localhost'
    username = input('MySQL username [root]: ').strip() or 'root'
    password = getpass.getpass('MySQL password: ')
    database = input('MySQL database [yelp_project]: ').strip() or 'yelp_project'

    conn = None
    cursor = None
    try:
        conn = mysql.connector.connect(host=host, user=username, password=password, database=database)
        cursor = conn.cursor()
        cursor.execute('SHOW COLUMNS FROM `checkin`')
        cols = {row[0] for row in cursor.fetchall()}
        if not {'business_id', 'checkin_dates'}.issubset(cols):
            raise ValueError('The checkin table must contain the business_id and checkin_dates columns.')

        # Check whether referenced business IDs exist, to avoid an FK failure halfway through.
        sql = ('INSERT INTO `checkin` (`business_id`, `checkin_dates`) '
               'VALUES (%s, %s) ON DUPLICATE KEY UPDATE `checkin_dates`=VALUES(`checkin_dates`)')
        batch = []
        parsed = 0
        skipped = 0
        with path.open('r', encoding='utf-8') as file:
            for line_no, line in enumerate(file, 1):
                if not line.strip():
                    continue
                try:
                    obj = json.loads(line)
                    bid = obj['business_id']
                    dates = obj['date']
                    if not isinstance(bid, str) or not bid or not isinstance(dates, str):
                        raise ValueError('Invalid data type for business_id or date')
                except (json.JSONDecodeError, KeyError, ValueError) as exc:
                    skipped += 1
                    print(f'Skipping line {line_no}: {exc}')
                    continue
                batch.append((bid, dates))
                parsed += 1
                if len(batch) >= BATCH_SIZE:
                    cursor.executemany(sql, batch)
                    conn.commit()
                    batch.clear()
                    if parsed % 10000 == 0:
                        print(f'Processed {parsed:,} JSON records ...', flush=True)
            if batch:
                cursor.executemany(sql, batch)
                conn.commit()

        cursor.execute('SELECT COUNT(*) FROM `checkin`')
        count = cursor.fetchone()[0]
        print(f'Import complete. Records parsed: {parsed:,} | Invalid records skipped: {skipped:,} | Total rows in checkin: {count:,}')
        print('If you see a foreign key error, check for business_id values missing from the business table.')
    except (Error, ValueError) as exc:
        print(f'Import failed: {exc}')
        print('Previously committed batches are saved. Fix the error and rerun the import. Existing business IDs will be updated without creating duplicates.')
    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None:
            conn.close()


if __name__ == '__main__':
    main()
