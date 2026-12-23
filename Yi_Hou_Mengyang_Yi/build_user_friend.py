#!/usr/bin/env python3
"""Build Yelp user_friend staging table from user.friends, safely."""
import csv
import getpass
import os
from pathlib import Path
import mysql.connector

DB = 'yelp_project'
STAGING = 'user_friend_staging'
BATCH_SIZE = 10000
AUDIT = Path(__file__).with_name('user_friend_missing_ids.csv')


def main():
    host = input('MySQL host [localhost]: ').strip() or 'localhost'
    username = input('MySQL username [root]: ').strip() or 'root'
    password = getpass.getpass('MySQL password: ')
    conn = mysql.connector.connect(host=host, user=username, password=password, database=DB)
    read_conn = None
    try:
        cur = conn.cursor()
        cur.execute("SHOW COLUMNS FROM `user` LIKE 'friends'")
        if not cur.fetchone():
            raise RuntimeError('user.friends column not found. Check your schema.')
        cur.execute("SHOW COLUMNS FROM `user` LIKE 'user_id'")
        if not cur.fetchone():
            raise RuntimeError('user.user_id column not found.')
        # Do not overwrite an existing staging table.
        cur.execute('SHOW TABLES LIKE %s', (STAGING,))
        if cur.fetchone():
            raise RuntimeError(f'{STAGING} already exists; inspect or rename it before rerunning.')
        cur.execute('SHOW FULL COLUMNS FROM `user` LIKE \'user_id\'')
        info = cur.fetchone()
        col_type, collation = info[1], info[2]
        if not col_type.lower().startswith(('varchar(', 'char(')):
            raise RuntimeError(f'Unexpected user_id type: {col_type}')
        collation_sql = f' COLLATE {collation}' if collation else ''
        cur.execute(f'''CREATE TABLE `{STAGING}` (
            `user_id` {col_type}{collation_sql} NOT NULL,
            `friend_id` {col_type}{collation_sql} NOT NULL,
            PRIMARY KEY (`user_id`, `friend_id`),
            INDEX `idx_friend_id` (`friend_id`),
            CONSTRAINT `fk_user_friend_staging_user` FOREIGN KEY (`user_id`)
                REFERENCES `user` (`user_id`) ON DELETE CASCADE ON UPDATE CASCADE,
            CONSTRAINT `fk_user_friend_staging_friend` FOREIGN KEY (`friend_id`)
                REFERENCES `user` (`user_id`) ON DELETE CASCADE ON UPDATE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4''')
        conn.commit()
        print('Staging table created. Reading user.friends ...')
        # A separate buffered cursor avoids unread-result conflicts.
        read_conn = mysql.connector.connect(host=host, user=username, password=password, database=DB)
        reader = read_conn.cursor(buffered=False)
        writer = conn.cursor()
        reader.execute('SELECT `user_id`, `friends` FROM `user`')
        processed = 0
        parsed = 0
        inserted = 0
        batch = []
        with AUDIT.open('w', newline='', encoding='utf-8-sig') as f:
            audit_writer = csv.writer(f)
            audit_writer.writerow(['user_id', 'friend_id', 'reason'])
            for user_id, friends in reader:
                processed += 1
                if friends is None:
                    continue
                if isinstance(friends, bytes):
                    friends = friends.decode('utf-8')
                friends = str(friends).strip()
                if not friends or friends.lower() == 'none':
                    continue
                for friend_id in friends.split(','):
                    friend_id = friend_id.strip()
                    if not friend_id or friend_id.lower() == 'none' or friend_id == user_id:
                        continue
                    parsed += 1
                    batch.append((user_id, friend_id))
                    if len(batch) >= BATCH_SIZE:
                        inserted += flush(writer, conn, batch, audit_writer)
                        batch.clear()
                if processed % 100000 == 0:
                    print(f'Processed {processed:,} users; {parsed:,} friend entries ...', flush=True)
            if batch:
                inserted += flush(writer, conn, batch, audit_writer)
        reader.close()
        writer.close()
        cur.execute(f'SELECT COUNT(*) FROM `{STAGING}`')
        total = cur.fetchone()[0]
        print(f'Users scanned: {processed:,}')
        print(f'Friend entries parsed: {parsed:,}')
        print(f'Valid unique rows in {STAGING}: {total:,}')
        print(f'Unresolved relationships audit: {AUDIT}')
        print('Production user_friend table was NOT changed.')
        print('Inspect staging and audit before renaming.')
        cur.close()
    finally:
        if read_conn:
            read_conn.close()
        conn.close()


def flush(writer, conn, batch, audit_writer):
    # Check friend IDs in batches, so missing references can be audited.
    # Dedup IDs before querying; queries remain safely parameterized.
    ids = list(set(friend_id for _, friend_id in batch))
    present = set()
    for start in range(0, len(ids), 1000):
        chunk = ids[start:start + 1000]
        placeholders = ','.join(['%s'] * len(chunk))
        writer.execute(f'SELECT `user_id` FROM `user` WHERE `user_id` IN ({placeholders})', chunk)
        present.update(row[0] for row in writer.fetchall())
    good = []
    for user_id, friend_id in batch:
        if friend_id in present:
            good.append((user_id, friend_id))
        else:
            audit_writer.writerow([user_id, friend_id, 'friend_id not in user table'])
    if good:
        writer.executemany(f'INSERT IGNORE INTO `{STAGING}` (`user_id`, `friend_id`) VALUES (%s, %s)', good)
        conn.commit()
    return len(good)


if __name__ == '__main__':
    main()
