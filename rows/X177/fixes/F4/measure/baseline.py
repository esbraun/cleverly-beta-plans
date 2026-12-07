"""X177-F4 before/after: default point balance calls at one thread (redraw pass only)."""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[v] = "1"
import sys, time, json, importlib.util
import numpy as np
sys.path.insert(0, "/home/user/x177-f4/src")
import cleverly.sensitivity._balance_bands as new
spec = importlib.util.spec_from_file_location("cleverly.sensitivity._old_bands", "/tmp/claude-0/f4/old_bands.py")
old = importlib.util.module_from_spec(spec); sys.modules[spec.name] = old; spec.loader.exec_module(old)

def lay_for(mod, K, est, n, m):
    rng = np.random.default_rng(0)
    X = rng.normal(size=(n, m))
    logits = np.column_stack([np.zeros(n)] + [1.2 * X[:, k % m] for k in range(K - 1)])
    sc = np.exp(logits); sc /= sc.sum(1, keepdims=True)
    C = mod.Contrast
    if est == "ate":
        cs = (C(1, (0,), None, (0, 1)),) if K == 2 else tuple(C(a, tuple(b for b in range(K) if b != a), None, tuple(range(K))) for a in range(K))
    elif est == "att":
        cs = tuple(C(a, (0,), a, (a,)) for a in range(1, K))
    else:
        cs = tuple(C(a, (0,), 0, (0,)) for a in range(1, K))
    return mod.layout(sc, np.clip(sc, 0.01, 0.99), np.ones(n), X, cs)

def run(mod, lay, B, reps):
    ts = []
    for r in range(reps):
        t = time.perf_counter(); mod._smd_null_draws(lay, B, mod.balance_stream(r)); ts.append(time.perf_counter() - t)
    return sorted(ts)[len(ts) // 2]

cells = [(2, "ate", 100_000, 1), (2, "ate", 100_000, 6), (2, "ate", 100_000, 11),
         (2, "ate", 300_000, 1), (2, "ate", 300_000, 6), (2, "ate", 300_000, 11),
         (3, "att", 300_000, 4), (5, "ate", 300_000, 4),
         (2, "ate", 1_000_000, 1), (2, "ate", 3_000_000, 1), (2, "ate", 5_000_000, 1), (2, "ate", 10_000_000, 1)]
OLD_LIMIT = 240  # seconds: an old call priced above this is reported from its count, not run
out = "/home/user/x177-f4-meas/baseline.jsonl"
done = {tuple(json.loads(l)["cell"]) for l in open(out)} if os.path.exists(out) else set()
for K, est, n, m in cells:
    if (K, est, n, m) in done:
        continue
    rec = {"cell": [K, est, n, m]}
    lay_n = lay_for(new, K, est, n, m)
    fam = lay_n.rows
    Bn = new.default_draws(lay_n, fam)
    rec["new"] = {"draws": Bn, "reference": "randomization" if Bn else "normal_large",
                  "priced_s": (Bn * new.draw_price(lay_n) / 1e12) if Bn else None,
                  "forced_s": new.forced_seconds(lay_n, fam)}
    if Bn:
        rec["new"]["measured_s"] = run(new, lay_n, Bn, 3 if n <= 300_000 else 1)
    lay_o = lay_for(old, K, est, n, m)
    Bo = old.default_draws(lay_o, fam)
    rec["old"] = {"draws": Bo, "reference": "randomization" if Bo else "normal_large"}
    if Bo:
        # time a slice of the old call and scale it, when the whole call would pass the limit
        probe = min(Bo, max(1, int(2e8 // n)))
        t = run(old, lay_o, probe, 1)
        est_s = t * Bo / probe
        rec["old"]["measured_s"] = run(old, lay_o, Bo, 1) if est_s <= OLD_LIMIT else None
        rec["old"]["scaled_s"] = est_s
    with open(out, "a") as f:
        f.write(json.dumps(rec) + "\n")
    print(rec, flush=True)
