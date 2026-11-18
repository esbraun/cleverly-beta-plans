"""Acceptance analysis: lower 95% (one-sided t) bound of off/on wall ratio, and hash equality."""
import json, math, sys
from statistics import mean, stdev
from scipy import stats
n, phase = int(sys.argv[1]), sys.argv[2]
p = [json.loads(l) for l in open('results.jsonl')]
p = [r for r in p if r['n'] == n and r.get('phase') == phase]
on = [r['final']['wall'] for r in p if r['mode'] == 'plain']
off = [r['final']['wall'] for r in p if r['mode'] == 'grid-off']
x = [math.log(b / a) for a, b in zip(on, off)]
k = len(x); m = mean(x); se = stdev(x) / math.sqrt(k)
lo = math.exp(m - stats.t.ppf(0.975, k - 1) * se)
print(n, 'pairs', k, 'ratio', round(math.exp(m), 4), 'lower95', round(lo, 4), 'pass>=1.25', lo >= 1.25,
      'hashes equal', len({r['final']['hash'] for r in p}) == 1, 'all completed', all(r['final']['status'] == 'completed' for r in p))
