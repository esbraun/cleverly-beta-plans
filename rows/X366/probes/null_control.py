"""Random weights over the settings: one line per fit. Run on main and on the trial patch, then compare.

python null_control.py OUT.json     (from the root of the checkout to test)
python null_control.py MAIN.json TRIAL.json
"""
import json, os, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.getcwd()]
if len(sys.argv) == 3:
    a, b = (json.load(open(f)) for f in sys.argv[1:])
    from collections import Counter
    c = Counter()
    for k in a:
        x, y = a[k], b[k]
        fx, fy = (isinstance(v, list) for v in (x, y))
        kind = ("same number" if x == y else "NUMBER MOVED") if fx and fy else "FINITE ON MAIN, REFUSED" if fx else f"main {x} -> trial {'finite' if fy else y}"
        c[kind] += 1
    for k, n in sorted(c.items()): print(n, k)
    sys.exit()
from routes import *
out = {}
for seed in range(60):
    rng = np.random.default_rng(seed); n = 60
    d = frame(np.arange(40), seed=seed).iloc[:n].reset_index(drop=True)
    d["V"] = rng.integers(0, 2, n) * 1.0
    d["wt"] = np.where(rng.uniform(size=n) < (0.2 if seed % 2 else 0.7), 0.0, rng.uniform(0.5, 2, n))
    for ts, cv in itertools.product(("pooled", "fold"), (False, True)):
        for a in ("ate", "att", "ey_obs", "par"):
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                try:
                    r = go(d, targeting_scheme=ts, cv_evaluation=cv, estimands=(a,), n_folds=8, random_state=seed, g_bounds=(.05, .95))
                    r = r.single() if hasattr(r, "single") else r
                    v = [(float(e.psi), float(e.variance)) for e in r.estimates.values()]
                    out[f"{seed} {ts} {cv} {a}"] = v if np.isfinite(v).all() else "nan"
                except Exception as x:
                    out[f"{seed} {ts} {cv} {a}"] = f"{type(x).__name__}: {str(x)[:45]}"
json.dump(out, open(sys.argv[1], "w"))
