"""Check exported report rows and render compact Markdown tables offline."""
import csv
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def report(folder):
    def read(name):
        with (folder / (name + '.csv')).open(encoding='utf8', newline='') as f:
            rows = list(csv.DictReader(f))
        require(rows, name + ' is empty')
        return rows

    markets, trends, annual, scores = [read(f'q{i}') for i in range(5, 9)]
    require(len(markets) <= 100 and len(trends) <= 500 and len(annual) <= 200
            and len(scores) <= 100, 'Report limit exceeded')
    for r in markets:
        p = float(r['percentile_rank'])
        require(0 <= p <= 1 and int(r['review_count']) >= 20
                and int(r['market_total_reviews']) >= max(1000, int(r['review_count']))
                and 1 <= float(r['avg_rating']) <= 5
                and all(r[k] in ('0', '1') for k in
                        ['top_10_percent', 'market_opportunity', 'underrecognized_business'])
                and (p == .1 or int(r['top_10_percent']) == (p < .1)), 'Q5 ranking')
    previous = {}
    for r in trends:
        key = r['category'], r['business_id']
        prior = previous.get(key)
        require(1 <= int(r['negative_rank']) <= 10 and int(r['total_reviews']) >= 20
                and 0 <= float(r['negative_percentage']) <= 100
                and 1 <= float(r['yearly_avg_rating']) <= 5, 'Q6 bounds')
        if prior:
            delta = float(r['yearly_avg_rating']) - float(prior['yearly_avg_rating'])
            require(r['previous_year'] == prior['review_year'] < r['review_year']
                    and r['previous_avg_rating'] == prior['yearly_avg_rating']
                    and abs(float(r['rating_change']) - delta) < .011
                    and (delta == 0 or int(r['declining_rating']) == (delta < 0)), 'Q6 lag')
        else:
            require(not any(r[k] for k in ['previous_year', 'previous_avg_rating', 'rating_change'])
                    and r['declining_rating'] == '0', 'Q6 first observation')
        previous[key] = r

    groups = {}
    for r in annual:
        key = r['city'], r['category']
        count, mean = int(r['review_count']), float(r['avg_rating'])
        require(count > 0 and 1 <= mean <= 5, 'Q7 bounds')
        if r['review_year'] == 'All Years':
            n, points = groups.pop(key)
            require(count == n and abs(mean - points/n) <= .0101, 'Q7 weighted subtotal')
        else:
            n, points = groups.get(key, (0, 0))
            groups[key] = n + count, points + mean * count
    require(not groups, 'Q7 incomplete rollup')
    last = 1
    for r in scores:
        score = float(r['quality_score'])
        require(0 <= score <= last and int(r['review_count']) >= 20
                and 0 <= float(r['rating_stddev']) <= 2, 'Q8 score order or bounds')
        last = score
    require(len({r['business_id'] for r in scores}) == len(scores), 'Q8 duplicates')

    lines = ['# Yelp BI report tables', '', 'Selected rows from the adjacent CSV files. Blank values indicate no prior observation.']
    def table(title, rows, columns):
        keys = columns.split()
        lines.extend(['', '## ' + title, '', '| ' + ' | '.join(k.replace('_', ' ').title() for k in keys) + ' |',
                      '|' + '---|' * len(keys)])
        for r in rows:
            lines.append('| ' + ' | '.join(r[k].replace('|', '&#124;').replace('\n', ' ') for k in keys) + ' |')

    table('Q5 · Opportunity candidates in active markets', markets[:5],
          'business_name city category avg_rating review_count market_avg_rating market_opportunity underrecognized_business')
    table('Q6 · Restaurant complaints and annual ratings', trends[:8],
          'business_name negative_percentage negative_rank review_year yearly_review_count yearly_avg_rating rating_change')
    table('Q7 · Philadelphia annual ratings and weighted subtotals',
          [r for r in annual if r['review_year'] >= '2019'], 'category review_year review_count avg_rating')
    table('Q8 · Highest composite scores', scores[:5],
          'business_name city avg_rating review_count rating_stddev quality_score')
    timing = read('timings')
    require(len(timing) == 4, 'Incomplete timing log')
    for i, (rec, rows) in enumerate(zip(timing, [markets, trends, annual, scores]), 5):
        require(rec['query'] == f'q{i}' and int(rec['rows']) == len(rows)
                and rec.get('ordered_match', 'yes') == 'yes', 'Timing mismatch')
    table('Local execution in seconds', timing, ' '.join(timing[0]))
    (folder / 'tables.md').write_text('\n'.join(lines) + '\n', encoding='utf8')
    print('Q5–Q8 checks passed')


if __name__ == '__main__':
    report(Path(__file__).resolve().parents[1] / 'results')
