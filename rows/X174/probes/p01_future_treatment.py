"""X174 p01: future_treatment witnesses and null level smoke (tmle 4b50873d).

(a) anticipation: C = Y1 + b*A2 (A2 moves C) -> should read nonzero.
(b) node mapping on a 3-node panel: C driven by A3 only; node=1 (A2) reads ~0, node=2 (A3) reads nonzero.
(c) null level: C independent of A2 given H_2, 200 reps n=1000, rejection rate at 0.05.
(d) a control driven by L2 through a nonlinear term that passes the linear floor (leakage via
    the history) with linear learners: does the reading stay ~0?
"""
from __future__ import annotations

import sys
import time
import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly.longitudinal import LTMLE
from cleverly.validation import refute

C = "ate_regimen[never vs always]"


def expit(x):
    return 1 / (1 + np.exp(-x))


def panel(n, seed, T=2):
    rng = np.random.default_rng(seed)
    w = rng.normal(size=n)
    d = {"W": w}
    a_prev = rng.binomial(1, expit(0.5 * w)).astype(float)
    d["A1"] = a_prev
    d["Y1"] = rng.binomial(1, expit(-0.5 + 0.4 * a_prev + 0.3 * w)).astype(float)
    for t in range(2, T + 1):
        l = rng.normal(size=n) + 0.5 * w + 0.5 * a_prev
        a = rng.binomial(1, expit(0.8 * l)).astype(float)
        d[f"L{t}"] = l
        d[f"A{t}"] = a
        a_prev = a
    d[f"Y{T}"] = rng.binomial(1, expit(-0.5 + 0.4 * a_prev + 0.3 * w)).astype(float)
    return pd.DataFrame(d), rng


def fit(frame, T=2):
    tv = [[]] + [["Y1", "L2"]] + [[f"L{t}"] for t in range(3, T + 1)]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return LTMLE(
            {"always": 1, "never": 0},
            outcome_learner=LogisticRegression(max_iter=1000),
            pseudo_learner=LinearRegression(),
            treatment_learner=LogisticRegression(max_iter=1000),
            n_folds=1, simultaneous=False, random_state=3,
        ).fit(frame, outcome=f"Y{T}", treatment=[f"A{t}" for t in range(1, T + 1)],
              baseline=["W"], time_varying=tv)


def run(result, control, node=1):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = refute(result, estimand=C, random_state=1, tests=("future_treatment",),
                   future_treatment_control=control, future_treatment_node=node)
    return r["future_treatment"]


def main(reps=200):
    out = []
    f, rng = panel(1500, 1)
    res = fit(f)
    for b in (0.0, 0.5, 1.0):
        c = f["Y1"].to_numpy() + b * f["A2"].to_numpy() + rng.normal(size=len(f))
        r = run(res, c)
        out.append(f"(a) anticipation b={b}: z={r.statistic:.2f} p={r.statistic_pvalue:.3g}")
    f3, rng = panel(1500, 2, T=3)
    res3 = fit(f3, T=3)
    c = 1.0 * f3["A3"].to_numpy() + rng.normal(size=len(f3))
    for node in (1, 2):
        try:
            r = run(res3, c, node)
            out.append(f"(b) C<-A3, node={node}: z={r.statistic:.2f}")
        except Exception as e:  # noqa: BLE001
            out.append(f"(b) node={node}: {type(e).__name__}: {e}")
    c = (f["L2"].to_numpy() ** 2) + 0.3 * rng.normal(size=len(f))
    try:
        r = run(res, c)
        out.append(f"(d) C=L2^2+noise, linear learners: z={r.statistic:.2f}  detail={r.detail[:200]}")
    except Exception as e:  # noqa: BLE001
        out.append(f"(d) {type(e).__name__}: {e}")
    print("\n".join(out), flush=True)
    rej, zs = 0, []
    t0 = time.time()
    for s in range(reps):
        f, rng = panel(1000, 1000 + s)
        res = fit(f)
        c = 0.5 * f["W"].to_numpy() + 0.5 * f["L2"].to_numpy() + rng.normal(size=len(f))
        r = run(res, c)
        zs.append(r.statistic)
        rej += r.statistic_pvalue < 0.05
    zs = np.array(zs)
    se = np.sqrt(0.05 * 0.95 / reps)
    out2 = (f"(c) null level: reps={reps} reject={rej / reps:.3f} (MC bound 0.05+-{2*se:.3f}) "
            f"mean z={zs.mean():.3f} sd z={zs.std():.3f} wall {time.time()-t0:.0f}s")
    print(out2)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 200)
