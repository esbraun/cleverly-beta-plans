"""C2 plan section 6 verdicts for the 1k/4k/8k acceptance pairs (phase ``accept``).

Ratio is candidate over baseline per pair, on the log scale; the one-sided limits use the 95%
two-sided t interval's bound, as in C1. 1k: wall upper bound at most 1.10 (or the mean difference
under the 0.05 s floor), incremental RSS upper bound at most 1.05 (or under the 20 MiB floor).
4k and 8k: wall upper bound at most 1.10; incremental RSS upper bound at most 1/1.5. Every pair's
output hash must be equal.
"""
import json, math
from statistics import mean, stdev
from scipy import stats

rows = [json.loads(l) for l in open('results.jsonl') if json.loads(l).get('phase') == 'accept']
ok_all = True
for n in (1000, 4000, 8000):
    b = [r['final'] for r in rows if r['n'] == n and r['arm'] == 'baseline']
    c = [r['final'] for r in rows if r['n'] == n and r['arm'] == 'candidate']
    hashes = all(x['hash'] == y['hash'] and x['status'] == y['status'] == 'completed' for x, y in zip(b, c))
    print(n, 'pairs', len(b), 'hashes equal', hashes); ok_all &= hashes and len(b) == len(c) == 7
    for key, lim, floor in (("wall", 1.10, 0.05),
                            ("incremental_rss", 1.05 if n == 1000 else 1 / 1.5, 20 * 2**20 if n == 1000 else None)):
        x = [math.log(y[key] / z[key]) for z, y in zip(b, c)]
        t = stats.t.ppf(0.975, len(x) - 1)
        upper = math.exp(mean(x) + t * stdev(x) / math.sqrt(len(x)))
        diff = mean(y[key] - z[key] for z, y in zip(b, c))
        ok = upper <= lim or (floor is not None and diff <= floor)
        ok_all &= ok
        print(f'  {key}: mean ratio {math.exp(mean(x)):.4f}, upper 95% {upper:.4f}, limit {lim:.4f}, '
              f'mean diff {diff:.4g}, {"PASS" if ok else "FAIL"}')
print('ALL PASS' if ok_all else 'SOME FAIL')
