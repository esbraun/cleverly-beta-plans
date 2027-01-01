from check import fit, convert, key, np
from collections import Counter

for n in (140, 1000):
    routes, gaps, flips = Counter(), [], 0
    for i in range(30):
        a = fit(i, n)
        x, y = a.estimates[key], convert(a, 7).estimates[key]
        routes[x.interval_scale, y.interval_scale, x.supplies_inference, y.supplies_inference] += 1
        if x.supplies_inference and y.supplies_inference:
            u, v = 7*np.array(x.plugin_interval), np.array(y.plugin_interval)
            gaps.append(max(abs(u-v)))
            flips += int((u.prod() <= 0) != (v.prod() <= 0))
    print(n, routes, sum(g > 1e-10 for g in gaps), np.round(np.median(gaps), 6),
          round(float(max(gaps)), 6), flips, flush=True)
