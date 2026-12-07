"""X177-F4: measure the point redraw pass per (draw x unit) and fit the price constants."""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[v] = "1"
import sys, time, json
import numpy as np
sys.path.insert(0, "/home/user/x177-f4/src")
import cleverly.sensitivity._balance_bands as bb

def lay_for(K, est, n, m, seed=0):
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(n, m))
    logits = np.column_stack([np.zeros(n)] + [1.2 * X[:, k % m] for k in range(K - 1)])
    sc = np.exp(logits); sc /= sc.sum(1, keepdims=True)
    C = bb.Contrast
    if est == "ate":
        cs = (C(1, (0,), None, (0, 1)),) if K == 2 else tuple(
            C(a, tuple(b for b in range(K) if b != a), None, tuple(range(K))) for a in range(K))
    elif est == "att":
        cs = tuple(C(a, (0,), a, (a,)) for a in range(1, K))
    else:
        cs = tuple(C(a, (0,), 0, (0,)) for a in range(1, K))
    return bb.layout(sc, np.clip(sc, 0.01, 0.99), np.ones(n), X, cs)

def measure(K, est, n, m):
    lay = lay_for(K, est, n, m)
    W = bb.gemm_columns(lay)
    b = bb.batch_size(n, W, K)
    draws = max(2 * b, min(400, int(3e8 // n)))  # at least two batches, about 3e8 elements
    draws = max(draws, 2)
    bb._smd_null_draws(lay, min(draws, b), bb.balance_stream(0))  # warm
    ts = []
    for r in range(3):
        t = time.perf_counter(); bb._smd_null_draws(lay, draws, bb.balance_stream(r)); ts.append(time.perf_counter() - t)
    per = sorted(ts)[1] / (draws * n) * 1e12  # ps per element
    return dict(K=K, est=est, n=n, m=m, W=W, batch=b, draws=draws, ps=per)

grid = []
for n in (50_000, 300_000):
    for K in (2, 3, 5):
        for est in ("ate", "att", "atc"):
            for m in (1, 4, 11, 30):
                grid.append((K, est, n, m))
for n in (3_000_000, 10_000_000):
    for K, est, m in ((2, "ate", 1), (2, "ate", 11), (2, "att", 4), (3, "att", 4), (5, "ate", 4)):
        grid.append((K, est, n, m))
out = []
path = "/home/user/x177-f4-meas/grid.jsonl"
done = set()
if os.path.exists(path):
    for line in open(path):
        r = json.loads(line); out.append(r); done.add((r["K"], r["est"], r["n"], r["m"]))
for key in grid:
    if key in done:
        continue
    r = measure(*key)
    out.append(r)
    with open(path, "a") as f:
        f.write(json.dumps(r) + "\n")
    print(r, flush=True)
