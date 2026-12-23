"""Export live examples and evaluate on a deterministic active-user cohort."""
import argparse
import csv
from pathlib import Path
from statistics import mean
from database import connect
from recommender import DEMO, recommend, query


def evaluate(db, size):
    trials, union, errors = [], set(), []
    for person in query(db, 'cohort', size=size):
        uid = person['user_id']
        test = query(db, 'history', uid=uid)[0]
        _, candidates, _ = recommend(db, uid, hidden=test['business_id'])
        union.update(r['business_id'] for r in candidates)
        score = next((r['predicted'] for r in candidates if r['business_id']==test['business_id']), None)
        error = None if score is None else abs(test['rating']-score)
        if error is not None:
            errors.append(error)
        trials.append(dict(user_id=uid, hidden=test['business_id'], actual=test['rating'],
                           predicted=score, absolute_error=error, candidates=len(candidates),
                           returned=min(10,len(candidates))))
        print(f'Evaluated {len(trials)}/{size} users', flush=True)
    n = len(trials)
    if not n:
        raise ValueError('No users with at least ten reviewed businesses')
    covered = sum(t['returned'] > 0 for t in trials)
    metrics = dict(users=n, covered=covered, coverage=covered/n, unique_candidates=len(union),
                   mean_returned=mean(t['returned'] for t in trials), predicted_holdouts=len(errors),
                   holdout_coverage=len(errors)/n, mae=mean(errors) if errors else None)
    return trials, metrics


def export(folder, name, rows):
    with (folder / (name+'.csv')).open('w', newline='', encoding='utf8') as f:
        if rows:
            writer = csv.DictWriter(f, fieldnames=rows[0])
            writer.writeheader()
            writer.writerows(rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--size', type=int, default=100)
    parser.add_argument('--user', default=DEMO)
    parser.add_argument('--out', type=Path, default=Path(__file__).with_name('exports'))
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    with connect() as db:
        db.start_transaction(readonly=True)
        neighbors, items, votes = recommend(db, args.user)
        for name, rows in [('history', query(db,'history',uid=args.user)), ('neighbors',neighbors),
                           ('top10',items), ('explanations',votes)]:
            export(args.out, name, rows)
        if items:
            print(items[0], flush=True)
        trials, metrics = evaluate(db, args.size)
        print(metrics)
        export(args.out, 'trials', trials)
        export(args.out, 'metrics', [metrics])
