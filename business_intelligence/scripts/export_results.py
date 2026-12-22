"""Run the BI reports through the MySQL client using its local login path."""
import argparse
import csv
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SQL = ROOT / 'sql'
OUT = ROOT / 'results'
MYSQL = shutil.which('mysql') or '/usr/local/mysql/bin/mysql'


def execute(statement):
    start = time.perf_counter()
    command = [MYSQL, '--login-path=' + os.getenv('BI_LOGIN', 'yelp'),
               '--xml', '--default-character-set=utf8mb4',
               '--database=' + os.getenv('DB_NAME', 'yelp_project')]
    result = subprocess.run(command, input=('START TRANSACTION READ ONLY;\n' +
                            statement + '\nROLLBACK;').encode(), stdout=subprocess.PIPE,
                            check=True)
    elapsed = time.perf_counter() - start
    rows = [{field.get('name'): field.text or '' for field in row}
            for row in ET.fromstring(result.stdout).findall('row')]
    if not rows:
        raise ValueError('Empty result. Check the database and filters.')
    return rows, elapsed


def save(folder, name, rows):
    with (folder / (name + '.csv')).open('w', newline='', encoding='utf8') as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def run():
    parser = argparse.ArgumentParser()
    parser.add_argument('--benchmark', action='store_true')
    parser.add_argument('--analyze', action='store_true')
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=OUT) as temp:
        folder = Path(temp)
        collect(args, folder)
        for file in folder.iterdir():
            file.replace(OUT / file.name)


def collect(args, folder):
    data, _ = execute((SQL / '00_data_validation.sql').read_text())
    save(folder, 'validation', data)
    print(data, flush=True)
    if not all(int(data[0][key]) for key in ('businesses', 'reviews', 'category_links')):
        raise ValueError('Empty source table')
    if any(int(data[0][key]) for key in ('orphan_links', 'invalid_stars', 'orphan_reviews')):
        raise ValueError('Integrity check failed')
    indexes, _ = execute((SQL / '05_query_optimization.sql').read_text().split(';')[0] + ';')
    save(folder, 'indexes', indexes)
    times = []
    for number, path in enumerate(sorted(SQL.glob('0[1-4]_*.sql')), 5):
        label = f'q{number}'
        versions = [('optimized', path)]
        if args.benchmark:
            versions.append(('baseline', SQL / 'baseline' / path.name))
        record = {'query': label}
        for version, source in versions:
            query = source.read_text()
            for mode in (['EXPLAIN', 'EXPLAIN ANALYZE'] if args.analyze else ['EXPLAIN']):
                plan, _ = execute(mode + '\n' + query)
                save(folder, f'{label}_{version}_{mode.lower().replace(" ", "_")}', plan)
            rows, seconds = execute(query)
            print(label, version, len(rows), round(seconds, 3), flush=True)
            record[version + '_seconds'] = round(seconds, 3)
            if version == 'optimized':
                reference = rows
                record['rows'] = len(rows)
                save(folder, label, rows)
            elif rows != reference or list(rows[0]) != list(reference[0]):
                raise ValueError(f'{label} ordered results differ')
            else:
                record['ordered_match'] = 'yes'
        times.append(record)
        save(folder, 'timings', times)
    import validate
    validate.report(folder)


if __name__ == '__main__':
    run()
