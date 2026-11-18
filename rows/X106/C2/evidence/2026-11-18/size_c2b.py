"""Size the C2b on/off pairs from the 5-pair pilot (plan 2.2 rule; claim: lower 95% bound of off/on >= 1.25)."""
import json, math, sys
from statistics import mean, stdev
from scipy import stats
n = int(sys.argv[1]); phase = sys.argv[2]
rows = [json.loads(l) for l in open('results.jsonl')]
p = [r for r in rows if r['n'] == n and r.get('phase') == phase]
on = [r['final']['wall'] for r in p if r['mode'] == 'plain']
off = [r['final']['wall'] for r in p if r['mode'] == 'grid-off']
x = [math.log(b / a) for a, b in zip(on, off)]
s = stdev(x); df = len(x) - 1
s80 = s * math.sqrt(df / stats.chi2.ppf(0.20, df)); obs = mean(x)
need = next((k for k in range(7, 31) if stats.t.ppf(0.975, k - 1) * s80 / math.sqrt(k) <= (obs - math.log(1.25)) / 2), None)
print(n, 'pilot off/on', round(math.exp(obs), 4), 'sd', round(s, 4), 's80', round(s80, 4), 'pairs', need if need else 'REVISE (>30)')
print('hashes equal', len({r['final']['hash'] for r in p}) == 1)
