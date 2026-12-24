"""Probe for rows/X315/independent-plan-review-3.md. Development only, no registered stream.

Plan rev 7 section 3 patched into cleverly-tmle codex/x315-variance @ 19982e5de59, on top of
independent_plan_review_2.py. Needs pandas and pyarrow. Run with the library checkout first:
    python independent_plan_review_3.py CHECKOUT run LAW SEED DRAWS FLOOR out.csv
    python independent_plan_review_3.py CHECKOUT read out.csv [more.csv ...]
    python independent_plan_review_3.py CHECKOUT ceiling LAW SEED DRAWS out.csv

run      refits each draw at 20 and under rev 7 with exposure floor FLOOR (the plan: 0.9591663)
ceiling  LAW cc1 or cc3, EY0 only. Falls in log SE per draw:
         bound        an upper bound on the fall of any member of yield-bound.md's class
         attained     the fall of the member the bound's solution picks
         truth_C      each level's multiplier replaced by its true value, floored at C times baseline
         truth_none   the same without a floor
"""

import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
import independent_plan_review_2 as two  # noqa: E402  (it patches the library)

RANGE = (10 + np.sqrt(19)) / 9
FLOORS = (np.sqrt(0.92), 0.9, 0.85, 0.8, 0.7)
SHARE = np.array([0.9, 0.1])  # controls, cases


def admissible(lo, hi, stats):
    """Rev 7: one range check on the original levels, and no cut with 160 on both sides."""
    _, T, _, count, _, _ = (s[lo:hi] for s in stats)
    if not (np.isfinite(T).all() and (T > 0).all()):
        return False
    left = np.cumsum(count)[:-1]
    if ((left >= two.POOL) & (count.sum() - left >= two.POOL)).any():
        return False
    return bool(T.max() / T.min() <= RANGE)


two.admissible = admissible


def variance(x, case):
    parts = [(SHARE[y], x[case == y]) for y in (0, 1)]
    return sum(p**2 / (len(z) * (len(z) - 1)) * ((z - z.mean()) ** 2).sum() for p, z in parts)


def best_union(A, B, Q, t, mass):
    """min B d + Q d^2 over one union's balanced boxes, as a dual value, and its d."""
    pooled = mass.sum() / A.sum()
    lo = np.minimum(np.maximum(np.minimum(t, pooled), two.C * t) - t, 0)
    hi = np.maximum(np.maximum(t, pooled) - t, 0)
    ends = np.r_[-(B + 2 * Q * lo) / A, -(B + 2 * Q * hi) / A]
    low, high = ends.min(), ends.max()
    for _ in range(60):
        lam = (low + high) / 2
        d = np.clip(-(B + lam * A) / (2 * Q), lo, hi)
        low, high = (lam, high) if (A * d).sum() > 0 else (low, lam)
    return (B * d + Q * d * d + lam * A * d).sum(), d


def class_bound(q, y, own, H, ids, mass, T, case):
    """yield-bound.md: variance now, its lower bound over the class, and the solution's own."""
    x = q + own * (y - q) * H
    size = np.bincount(case)
    a = (SHARE**2 / (size * (size - 1)))[case]
    mean = np.array([x[case == v].mean() for v in (0, 1)])[case]
    rho = np.array([own[case == v].mean() for v in (0, 1)])[case]
    K, t, A = len(T), 1 / T, mass * T
    slope = own * (y - q) * H / t[ids]
    B = np.bincount(ids, weights=2 * a * (x - mean) * slope, minlength=K)
    Q = np.bincount(ids, weights=a * (1 - rho) * slope**2, minlength=K)
    best, came, step = np.r_[0.0, np.full(K, np.inf)], [0] * (K + 1), {}
    for j in range(1, K + 1):
        for i in range(j):
            s = slice(i, j)
            cost, step[i, j] = (0, np.zeros(1)) if j == i + 1 else best_union(
                A[s], B[s], Q[s], t[s], mass[s])
            if best[i] + cost < best[j]:
                best[j], came[j] = best[i] + cost, i
    d, j = np.zeros(K), K
    while j:
        d[came[j] : j] = step[came[j], j]
        j = came[j]
    now = variance(x, case)
    return now, now + best[K], variance(x + slope * d[ids], case)


def ceiling(law, seed, draws, path):
    from tests.studies import _case_control_known_prevalence_law as cc

    seen = {}

    def spy(*args, **kwargs):
        kwargs["guard"] = False
        seen["args"] = args
        return two.shipped(*args, **kwargs)

    two.tmle.variance_mechanism = spy
    rows = []
    for i in range(draws):
        r = two.fitter(law, np.random.default_rng([990316, sum(map(ord, law)), seed, i]))()
        raw, shape, _, column, w = seen["args"][:5]
        s, w, own = shape[:, 0], np.asarray(w, float), (np.asarray(column) == 0).astype(float)
        _, ids = two.cal.calibrate(raw[:, 0], own, w, 20)
        mass, T, *_ = two.level_stats(s, own, w, ids)
        H = 1 / two.cal._truncated(two.cal.level_rescaled(s, own, w, ids), None)
        q = np.asarray(next(iter(r.fluctuations.values())).targeted.arms[0.0])
        y = np.asarray(r.data.outcome, float)
        case = y.astype(int)
        now, lower, attained = class_bound(q, y, own, H, ids, mass, T, case)
        X = pd.DataFrame(np.asarray(r.data.covariates), columns=list(r.data.covariate_names))
        g0 = 1 - np.asarray(cc.treatment(X["W1"], X["W2"]))
        true = mass / np.bincount(ids, weights=w * g0 / s, minlength=len(T))

        def fall(z):
            H_new = np.maximum(z[ids] / s, 1)
            return 0.5 * np.log(now / variance(q + own * (y - q) * H_new, case))

        row = {"law": law, "seed": seed, "i": i, "bound": 0.5 * np.log(now / lower),
               "attained": 0.5 * np.log(now / attained),
               "se_over_bare": r.estimates["ey0"].std_error / np.sqrt(now)}
        row |= {f"truth_{c:.3f}": fall(np.maximum(true, c / T)) for c in FLOORS}
        rows.append(row | {"truth_none": fall(true)})
    d = pd.DataFrame(rows)
    d.to_csv(path, index=False)
    d = d.drop(columns=["law", "seed", "i"])
    print(pd.DataFrame({"mean": d.mean(), "mcse": d.sem()}).round(5).to_string())


if __name__ == "__main__":
    warnings.filterwarnings("ignore")
    mode, rest = sys.argv[2], sys.argv[3:]
    if mode == "read":
        two.read(rest)
    elif mode == "ceiling":
        ceiling(rest[0], int(rest[1]), int(rest[2]), rest[3])
    else:
        two.C = float(rest[3])
        two.run(rest[0], int(rest[1]), int(rest[2]), ["20", "P"], rest[4])
