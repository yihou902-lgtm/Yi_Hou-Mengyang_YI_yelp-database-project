"""Read-only integration checks against the cleaned project database."""
from math import isclose
from database import connect
from recommender import DEMO, query, recommend

with connect() as db, db.cursor() as cur:
    db.start_transaction(readonly=True)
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
        print("Checking filters", city, category, flush=True)
        _, subset, _ = recommend(db, DEMO, city, category)
        assert subset
        for item in subset:
            assert not city or item['city'] == city
            if category:
                cur.execute('SELECT 1 FROM business_category WHERE business_id=%s AND category=%s',
                            (item['business_id'], category))
                assert cur.fetchone()
    assert not recommend(db, 'missing')[1]
    hidden = history[0]['business_id']
    _, candidates, _ = recommend(db, DEMO, hidden=hidden)
    seen = {r['business_id'] for r in history} - {hidden}
    assert seen.isdisjoint(r['business_id'] for r in candidates)
    print('PASS: exclusion, ranking, explanations, filters, cold start, holdout exclusion')
