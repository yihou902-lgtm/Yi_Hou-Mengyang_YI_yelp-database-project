#!/usr/bin/env python3
"""Import Yelp JSONL checkins into yelp_project.checkin (business_id, checkin_dates)."""
import getpass
import json
from pathlib import Path

import mysql.connector
from mysql.connector import Error

BATCH_SIZE = 1000


def main():
    raw_path = input('Yelp checkin JSON 文件路径: ').strip().strip('"').strip("'")
    path = Path(raw_path).expanduser()
    if not path.is_file():
        print(f'文件不存在: {path}')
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
            raise ValueError('checkin 表必须包含 business_id 和 checkin_dates 字段。')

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
                        raise ValueError('business_id/date 类型不正确')
                except (json.JSONDecodeError, KeyError, ValueError) as exc:
                    skipped += 1
                    print(f'跳过第 {line_no} 行: {exc}')
                    continue
                batch.append((bid, dates))
                parsed += 1
                if len(batch) >= BATCH_SIZE:
                    cursor.executemany(sql, batch)
                    conn.commit()
                    batch.clear()
                    if parsed % 10000 == 0:
                        print(f'已处理 {parsed:,} 条 JSON 记录 ...', flush=True)
            if batch:
                cursor.executemany(sql, batch)
                conn.commit()

        cursor.execute('SELECT COUNT(*) FROM `checkin`')
        count = cursor.fetchone()[0]
        print(f'完成！解析记录: {parsed:,}；跳过无效记录: {skipped:,}；checkin 表总行数: {count:,}')
        print('提示：若出现外键错误，说明 JSON 中有 business_id 不在 business 表中。')
    except (Error, ValueError) as exc:
        print(f'导入失败: {exc}')
        print('之前已经提交的批次仍保留；修复后可重新运行，重复 business_id 会更新而不是重复插入。')
    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None:
            conn.close()


if __name__ == '__main__':
    main()
