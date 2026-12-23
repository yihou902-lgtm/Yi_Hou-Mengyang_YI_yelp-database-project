"""Rebuild Yelp business_category using a local official taxonomy CSV.

Run from the folder containing yelp_official_categories.csv.
Requires: pip install mysql-connector-python
Never calls Yelp API. Keeps the old table as a backup.
"""
import csv
import getpass
from collections import Counter
from functools import lru_cache
from pathlib import Path

import mysql.connector

DB = 'yelp_project'
CSV_PATH = Path(__file__).resolve().parent / 'yelp_official_categories.csv'
STAGING = 'business_category_csv_staging'
BACKUP = 'business_category_before_csv_backup'
AUDIT = Path(__file__).resolve().parent / 'business_category_unverified.csv'
BATCH_SIZE = 3000


def load_names():
    if not CSV_PATH.is_file():
        raise FileNotFoundError(f'CSV not found: {CSV_PATH}')
    with CSV_PATH.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames or 'category_name' not in reader.fieldnames:
            raise ValueError('CSV must contain category_name column')
        names = {r['category_name'].strip() for r in reader if r['category_name'].strip()}
    if not names:
        raise ValueError('Official taxonomy is empty')
    return names


def make_splitter(names):
    """Maximize exact official matches; unknown comma-separated tokens are flagged."""
    @lru_cache(maxsize=120000)
    def split(raw):
        parts = raw.split(', ')
        n = len(parts)
        # Score: minimize unverified tokens, then minimize number of pieces.
        best = [None] * (n + 1)
        best[n] = (0, 0, ())
        for i in range(n - 1, -1, -1):
            choices = []
            for j in range(i + 1, n + 1):
                label = ', '.join(parts[i:j])
                if label in names:
                    missing, count, path = best[j]
                    choices.append((missing, count + 1, ((label, True),) + path))
            missing, count, path = best[i + 1]
            choices.append((missing + 1, count + 1, ((parts[i], False),) + path))
            best[i] = min(choices, key=lambda x: (x[0], x[1]))
        return best[0][2]
    return split


def main():
    names = load_names()
    split = make_splitter(names)
    print(f'Loaded {len(names):,} distinct official category names from {CSV_PATH.name}')
    password = getpass.getpass('MySQL root password: ')
    conn = mysql.connector.connect(host='localhost', user='root', password=password,
                                   database=DB, charset='utf8mb4', autocommit=False)
    cur = conn.cursor()
    # Buffered cursor consumes SELECT results before writes on the same connection.
    # Prevents mysql.connector.errors.InternalError: Unread result found.
    source = conn.cursor(buffered=True)
    try:
        cur.execute('SHOW TABLES LIKE %s', (BACKUP,))
        if cur.fetchone():
            raise RuntimeError(f'Backup table {BACKUP} already exists; inspect/rename it before rerunning.')
        cur.execute('SHOW TABLES LIKE %s', ('business_category',))
        exists = cur.fetchone() is not None
        if exists:
            cur.execute('''SELECT TABLE_NAME, CONSTRAINT_NAME
                           FROM information_schema.KEY_COLUMN_USAGE
                           WHERE REFERENCED_TABLE_SCHEMA=%s AND REFERENCED_TABLE_NAME=%s''',
                        (DB, 'business_category'))
            refs = cur.fetchall()
            if refs:
                raise RuntimeError(f'Other tables reference business_category; cannot safely swap: {refs}')
        cur.execute(f'DROP TABLE IF EXISTS `{STAGING}`')
        cur.execute(f'''CREATE TABLE `{STAGING}` (
            business_id VARCHAR(32) NOT NULL,
            category VARCHAR(255) NOT NULL,
            PRIMARY KEY (business_id, category),
            INDEX idx_category (category),
            CONSTRAINT fk_category_csv_staging_business FOREIGN KEY (business_id)
              REFERENCES business(business_id) ON DELETE CASCADE ON UPDATE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci''')
        conn.commit()
        source.execute('SELECT business_id, categories FROM business ORDER BY business_id')
        batch, total, unknown, count = [], 0, Counter(), 0
        with AUDIT.open('w', newline='', encoding='utf-8-sig') as f:
            audit = csv.writer(f)
            audit.writerow(['business_id', 'original_categories', 'unverified_category'])
            for business_id, raw in source:
                total += 1
                if not raw or not raw.strip():
                    continue
                labels = split(raw.strip())
                for label, verified in dict.fromkeys(labels):
                    label = label.strip()
                    if not label:
                        continue
                    if len(label) > 255:
                        raise ValueError(f'Category exceeds VARCHAR(255): {label!r}')
                    batch.append((business_id, label))
                    if not verified:
                        unknown[label] += 1
                        audit.writerow([business_id, raw, label])
                if len(batch) >= BATCH_SIZE:
                    cur.executemany(f'INSERT IGNORE INTO `{STAGING}` (business_id, category) VALUES (%s, %s)', batch)
                    conn.commit()
                    count += len(batch)
                    batch.clear()
                if total % 20000 == 0:
                    print(f'Processed {total:,} businesses...', flush=True)
            if batch:
                cur.executemany(f'INSERT IGNORE INTO `{STAGING}` (business_id, category) VALUES (%s, %s)', batch)
                conn.commit()
                count += len(batch)
        source.close()
        cur.execute(f'SELECT COUNT(*) FROM `{STAGING}`')
        staged = cur.fetchone()[0]
        print(f'Businesses: {total:,}; staging category rows: {staged:,}')
        print(f'Unverified category assignments: {sum(unknown.values()):,}; distinct unverified names: {len(unknown):,}')
        print(f'Unverified audit CSV: {AUDIT}')
        if unknown:
            print('Examples:', unknown.most_common(12))
            print('NOTE: Some historical dataset labels are absent from the supplied official CSV.')
            print('Those labels are split at comma+space and listed in the audit; review them.')
        # No production swap until user explicitly accepts unverified fallback.
        if unknown:
            print(f'SAFETY STOP: Staging table `{STAGING}` is ready, but production unchanged.')
            print('Review the audit and resolve unverified labels before replacing business_category.')
            return
        if exists:
            cur.execute(f'RENAME TABLE `business_category` TO `{BACKUP}`, `{STAGING}` TO `business_category`')
            print(f'SUCCESS: business_category rebuilt; old data saved as {BACKUP}')
        else:
            cur.execute(f'RENAME TABLE `{STAGING}` TO `business_category`')
            print('SUCCESS: business_category created')
    except Exception:
        conn.rollback()
        raise
    finally:
        try: source.close()
        except Exception: pass
        cur.close()
        conn.close()


if __name__ == '__main__':
    main()
