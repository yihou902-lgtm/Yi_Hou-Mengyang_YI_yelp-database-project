"""Integration tests on the isolated prefix database only."""
from math import isclose
from database import connect
from recommender import ALGORITHM, DEMO, query, recommend, save_snapshot

with connect() as db, db.cursor() as cur:
    if db.database != 'yi_yelp_sample':
        raise SystemExit('Use only the disposable yi_yelp_sample database')
    history = query(db, 'history', uid=DEMO)
    neighbors, items, votes = recommend(db, DEMO)
    assert len(items) == 10 and min(n['shared'] for n in neighbors) >= 3
    assert not {r['business_id'] for r in history}.intersection(i['business_id'] for i in items)
    for rank, item in enumerate(items, 1):
        vs = [v for v in votes if v['business_id'] == item['business_id']]
        assert len(vs) == item['supporters'] >= 2 and rank == item['position_no']
        assert 1 <= item['predicted'] <= 5
        assert isclose(item['predicted'], sum(v['rating']*v['similarity'] for v in vs)
                       / sum(v['similarity'] for v in vs))
    for city, category in [('Philadelphia',''), ('','Restaurants'), ('Philadelphia','Restaurants')]:
        _, subset, _ = recommend(db, DEMO, city, category)
        assert subset and all((not city or r['city']==city) and
                              (not category or category in r['categories']) for r in subset)
    assert not recommend(db, 'missing')[1]
    # Compare the software holdout with physically removing the same rows and rolling back.
    hidden = history[0]['business_id']
    test_neighbors, test_items, _ = recommend(db, DEMO, hidden=hidden)
    try:
        cur.execute('DELETE FROM review WHERE user_id=%s AND business_id=%s', (DEMO,hidden))
        baseline, top, _ = recommend(db, DEMO)
        assert baseline == test_neighbors and top == test_items[:10]
    finally:
        db.rollback()
    save_snapshot(db, DEMO, items)
    save_snapshot(db, DEMO, subset)
    cur.execute('SELECT business_id,CAST(recommendation_score AS DOUBLE),rank_position FROM recommendation '
                'WHERE user_id=%s AND algorithm=%s ORDER BY rank_position', (DEMO, ALGORITHM))
    saved = cur.fetchall()
    assert len(saved)==len(subset)
    assert all(b==r['business_id'] and isclose(s*5,r['predicted'],abs_tol=1e-6)
               and p==r['position_no'] for (b,s,p),r in zip(saved,subset)), (saved, [r["predicted"] for r in subset])
    save_snapshot(db, DEMO, items)
    print('PASS: exclusion, ranking, explanations, filters, cold start, holdout, snapshot replacement')
