"""Run the same MySQL queries for the browser, exports and offline evaluation."""
from pathlib import Path
import json
from decimal import Decimal

SQL = {}
for block in Path(__file__).with_name('recommendation_queries.sql').read_text().split('-- name: ')[1:]:
    key, statement = block.split('\n', 1)
    SQL[key] = statement.strip()

ALGORITHM = 'yi_user_cosine_v1'
DEMO = '_BcWyKQL16ndpBdggh2kNA'


def query(db, key, **params):
    with db.cursor(dictionary=True) as cur:
        cur.execute(SQL[key], params)
        return [{k: float(v) if isinstance(v, Decimal) else v for k, v in row.items()}
                for row in cur.fetchall()]


def recommend(db, uid, city='', category='', hidden=None):
    params = dict(uid=uid, hidden=hidden)
    neighbors = query(db, 'neighbors', **params)
    rows = query(db, 'candidates', **params, city=city or None, category=category or None,
                 neighbors=json.dumps(neighbors), evaluate=int(hidden is not None)) if neighbors else []
    items, explanations = {}, []
    for row in rows:
        vote = {k: row.pop(k) for k in ('supporter', 'rating', 'similarity')}
        items[row['business_id']] = row
        explanations.append(dict(position_no=row['position_no'], business_id=row['business_id'],
                                 name=row['name'], **vote))
    return neighbors, list(items.values()), explanations


def save_snapshot(db, uid, items):
    """Use a dedicated connection. An empty result clears an older snapshot."""
    try:
        with db.cursor() as cur:
            cur.execute(SQL['lock'], (uid,))
            if not cur.fetchone():
                raise ValueError('Unknown user')
            cur.execute(SQL['clear'], (uid, ALGORITHM))
            if items:
                cur.executemany(SQL['save'], [
                    (uid, r['business_id'], min(1, r['predicted']/5), ALGORITHM, r['position_no'])
                    for r in items[:10]])
        db.commit()
    except Exception:
        db.rollback()
        raise
