"""Size the C2 1k/4k/8k acceptance pairs from the 5-pair pilot (X106 plan 2.2 rule, C1's size.py).

1k: wall at most 1.10, incremental RSS at most 1.05. 4k and 8k: wall at most 1.10, incremental RSS
at least 1.5 times lower (limit 1/1.5 on candidate over baseline).
"""
import json, math
from statistics import mean, stdev
from scipy import stats

rows = [json.loads(l) for l in open('results.jsonl')]
LIMITS = {1000: (("wall", 1.10), ("incremental_rss", 1.05)),
          4000: (("wall", 1.10), ("incremental_rss", 1 / 1.5)),
          8000: (("wall", 1.10), ("incremental_rss", 1 / 1.5))}
for n, specs in LIMITS.items():
    p = [r for r in rows if r['n'] == n and r['mode'] == 'plain' and r.get('phase') == 'pilot']
    b = [r['final'] for r in p if r['arm'] == 'baseline']
    c = [r['final'] for r in p if r['arm'] == 'candidate']
    for key, lim in specs:
        x = [math.log(cc[key] / bb[key]) for bb, cc in zip(b, c)]
        s = stdev(x); df = len(x) - 1
        s80 = s * math.sqrt(df / stats.chi2.ppf(0.20, df)); obs = mean(x)
        need = next((k for k in range(7, 31)
                     if stats.t.ppf(0.975, k - 1) * s80 / math.sqrt(k) <= (math.log(lim) - obs) / 2), None)
        print(n, key, 'pilot ratio', round(math.exp(obs), 4), 'sd', round(s, 4), 's80', round(s80, 4),
              'pairs', need if need else 'REVISE (>30)')
