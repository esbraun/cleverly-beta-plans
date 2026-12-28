"""Root check on designs that the estimator accepts, against the answer known from a clean coding.
A K-level factor by the arm; some cells cost nothing (a true separation) or hold interior outcomes.
Codings: indicators, raw and shifted polynomials of the level (a calendar year), random mixes."""

import sys, numpy as np
from cleverly.fluctuation._score import finite_root, separated_rows, certified_root
from cleverly.msm import _MIN_RCOND

r = np.random.default_rng(int(sys.argv[1]))
from collections import Counter

C = Counter()
bad = []
for it in range(int(sys.argv[2])):
    K = r.integers(2, 6)
    n = int(r.choice([200, 1000]))
    s = r.integers(0, K, n)
    sep = r.random() < 0.5
    kind = r.choice(["binary", "interior", "mixed"])
    base = 10.0 ** r.uniform(-6, -0.5)
    q = np.clip(base * np.exp(r.normal(size=n)), 1e-12, 0.9)
    y = (
        (r.random(n) < max(base, 0.03)) * 1.0
        if kind == "binary"
        else np.clip(q * r.gamma(2, 0.5, n), 1e-12, 0.95)
    )
    if kind == "mixed":
        y = np.where(r.random(n) < 0.4, 0, y)
    if sep:
        k = r.integers(K)
        y[s == k] = 0
        q[s == k] = np.minimum(q[s == k], 1e-7) if r.random() < 0.5 else q[s == k]
    truth = not any(
        (s == k).any() and (np.all(y[s == k] == 0) or np.all(y[s == k] == 1))
        for k in range(K)
    )
    w = np.exp(r.normal(size=n) * r.choice([0, 1, 2]))
    w /= w.mean()
    cod = r.choice(["ind", "year", "shift", "mix"])
    D = np.eye(K)[s]
    if cod == "ind":
        X = np.column_stack([np.ones(n), D[:, 1:]])
    elif cod == "year":
        X = np.column_stack([(s + 2000.0) ** j for j in range(K)])
    elif cod == "shift":
        X = np.column_stack([(s + 10 ** r.uniform(0, 3)) ** j for j in range(K)])
    else:
        X = D @ (r.normal(size=(K, K)) + 10 ** r.uniform(0, 4) * r.normal(size=(1, K)))
    rc = 1 / np.linalg.cond((X * w[:, None]).T @ X / n)
    if not rc >= _MIN_RCOND:
        C[cod, "refused as collinear"] += 1
        continue
    h = X / np.clip(r.uniform(0.02, 1, n), 0.02, 1)[:, None]
    got = finite_root(h, y, w, q)
    C[cod, "sep" if not truth else "root", "ok" if got == truth else "WRONG"] += 1
    if got != truth:
        bad.append(
            (cod, kind, K, n, "%.1e" % rc, truth, got, bool(certified_root(h, y, w, q)))
        )
    if got == truth and not truth:
        want = np.isin(
            s, [k for k in range(K) if np.all(y[s == k] == 0) or np.all(y[s == k] == 1)]
        )
        C[
            "count", "ok" if np.array_equal(separated_rows(h, y, w), want) else "WRONG"
        ] += 1
for k, v in sorted(C.items(), key=str):
    print(k, v)
print(bad[:8])
