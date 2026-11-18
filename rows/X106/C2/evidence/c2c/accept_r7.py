"""Evaluate R7 acceptance (phase c2c-32k): pairs, ratio bound vs T, memory readings (plan 2.2, margin 1.15)."""
import json, math, sys
from statistics import mean, median, stdev
from scipy import stats
T = float(open('r7-threshold.txt').read()); M = 1.15; PHASE = 'c2c-32k'
rows = [json.loads(l) for l in open('results.jsonl')]
p = [r for r in rows if r['phase'] == PHASE]
a = [r for r in p if r['mode'] == 'plain']; b = [r for r in p if r['mode'] == 'n-jobs=4']
fa = [r['final'] for r in a]; fb = [r['final'] for r in b]
print('pairs', len(fa), len(fb), 'statuses', {f['status'] for f in fa + fb}, 'hashes equal', len({f['hash'] for f in fa + fb}) == 1)
x = [math.log(u['wall'] / v['wall']) for u, v in zip(fa, fb)]
k = len(x); s = stdev(x); lb = math.exp(mean(x) - stats.t.ppf(.975, k - 1) * s / math.sqrt(k))
print('walls 1t', [round(f['wall']) for f in fa], 'median', round(median(f['wall'] for f in fa)))
print('walls 4t', [round(f['wall']) for f in fb], 'median', round(median(f['wall'] for f in fb)))
print('ratio', round(math.exp(mean(x)), 4), 'lower95', round(lb, 4), 'T', T, 'ratio PASS', lb >= T)
print('incremental_rss 1t', [f['incremental_rss'] for f in fa]); print('incremental_rss 4t', [f['incremental_rss'] for f in fb])
ok = True
for i, r in enumerate(b):
    st = r['stages']; w = next(s for s in st if s.get('stage') == 'walk_prediction')
    ph = w['phases']; base = w['vmrss']
    passes = [s for s in st if s.get('stage') == 'pass']
    out = []
    for j, s in enumerate(passes):
        bound = ph['off_grid'] if j == len(passes) - 1 else ph['walk']
        rd = s['peak_since_last'] - base
        out.append((round(rd / bound, 3))); ok &= rd <= M * bound
    tot = r['final']['incremental_rss']; tb = max(ph['walk'], ph['off_grid']); ok &= tot <= M * tb
    print(f'4t run {i+1}: pass readings/prediction', out, 'fit total/prediction', round(tot / tb, 3))
print('memory PASS (all readings <= %.2fx)' % M, ok)
