from collections import Counter
from time import process_time
from base import fit, np, pd, seed

start = process_time()
for k, p, matched in [(40, .4, False), (40, .4, True), (40, .05, True), (100, .1, True)]:
    counts = Counter()
    for i in range(100):
        rng = np.random.default_rng([seed, k, round(p * 100), int(matched), i + 1])
        m = 2 if matched else 12
        w = np.repeat(np.arange(k) % 2, m) if matched else rng.integers(2, size=k*m)
        a = np.concatenate([rng.permutation(np.arange(m) % 2) for _ in range(k)])
        y = rng.binomial(1, p, size=k*m)
        s = w / 8
        d = pd.DataFrame(dict(A=a, W=w, Y=y, S=s, Z=-s, G=np.arange(k*m)//m))
        r, warnings = fit(d)
        if isinstance(r, str):
            counts["X409" if "no standard error above rounding" in r else r[:40]] += 1
        else:
            counts[r.status] += 1
    print(k, p, matched, counts, flush=True)
print("CPU seconds", round(process_time()-start, 2))
