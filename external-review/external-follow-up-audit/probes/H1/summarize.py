"""Recompute the reported timing medians, slopes and exploratory extrapolations."""
import json
import math
import random
from pathlib import Path
from statistics import linear_regression, median

random.seed(402)  # arithmetic only, no new observations
root = Path(__file__).resolve().parents[2] / 'runs'
point = []
for file in sorted((root / 'H1').glob('L0-*.jsonl')) + [root / 'H2' / (k + '.jsonl') for k in ('long', 'surv')]:
    records = [json.loads(s) for s in file.read_text(encoding='utf-8-sig').splitlines()]
    assert [x['i'] for x in records] == [0, 1, 2, 3]
    assert len({r['ate'] for r in records}) == 1
    cold = records[0]
    entry = {k: cold[k] for k in ('n', 'p', 'fits')}
    entry['cold'] = cold['wall']
    for key in ('wall', 'learner', 'overhead', 'assess', 'support', 'evalue', 'forest'):
        if key in cold:
            entry[key] = median(r[key] for r in records[1:])
    peak = max(records, key=lambda r: r['peak'])
    entry['peak_MiB'] = peak['peak'] / 2**20
    entry['input_equivalents'] = (peak['peak']-peak['base']) / (8*entry['n']*entry['p'])
    entry['delta_MiB'] = max(r['peak']-r['base'] for r in records) / 2**20
    print(file.name, json.dumps(entry))
    if 'family' not in cold:
        point.append(entry)
print('Expect six L0 medians with the first assessment slower than the fit. Count:',
      sum(row['assess'] > row['wall'] for row in point))

def slope(rows, x, y):
    return linear_regression([math.log(r[x]) for r in rows],
                             [math.log(r[y]) for r in rows]).slope

base = next(r for r in point if (r['n'],r['p']) == (100000,100))
for key in ('overhead','assess','support','evalue','forest','delta_MiB'):
    a = slope([r for r in point if r['p'] == 100], 'n', key)
    b = slope([r for r in point if r['n'] == 100000], 'p', key)
    print(key, 'n and p slopes', round(a,3), round(b,3))
    if key in ('overhead','delta_MiB'):
        for n,p in [(1000000,100), (100000,1000), (1000000,300)]:
            print('extrap.', key, n, p, base[key]*(n/100000)**a*(p/100)**b)
