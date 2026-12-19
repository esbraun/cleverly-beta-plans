"""Preregistration in briefs/E-{1,2,3}.md. Run with 'pilot', 'main', or 'repeat' and optional cell ids."""
import json
import sys
import time
import warnings
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import binom
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures

from cleverly import ATE, CausalStudy, PointTreatment


def fit(base, i, rep):
    seq = np.random.SeedSequence([base, i, rep])
    rng = np.random.default_rng(seq)
    n = (2000, 2000, 1000, 2000, 500, 500, 1000, 500, 2000, 1000, 2000, 500)[i]
    p = {4: 25, 5: 250}.get(i, 1)
    frame = pd.DataFrame(rng.normal(size=(n, p)), columns=[f"W{j+1}" for j in range(p)])
    adjustment = tuple(frame.columns)
    if i in (3, 8):
        frame["W1"] = rng.binomial(1, .5, n)
    w = frame["W1"].to_numpy()
    if i in (6, 9):
        frame["W1"] = pd.Categorical(rng.integers(100 if i == 6 else 50, size=n).astype(str))
    g = np.where(w == 0, .015, .5) if i == 3 else .5
    a = rng.binomial(1, g, n)
    q = LinearRegression()
    if i in (2, 3, 7, 11):
        q = LogisticRegression(C=np.inf, max_iter=1000)
        risk = .01 + .04*a if i == 2 else .2 + .2*a
        if i in (7, 11):
            groups = np.repeat(np.arange(20), [10]*19 + [310] if i == 7 else [20]*19 + [120])
            frame["group"] = groups
            risk += .15*rng.choice([-1, 1], 20)[groups]
        y = rng.binomial(1, risk)
    else:
        u = rng.normal(size=n)
        y = (0 if i in (6, 9) else w) + .25*a + (.1 if i in (0, 1, 10) else 1)*u
        if i == 1:
            y += a*(np.exp(3*rng.normal(size=n)-4.5)-1)
        if i == 10:
            shocks = a*rng.binomial(1, .001, n)
            y += 1000*shocks - a
        if i == 8:
            y += 4*a*(w-.5)
            q = make_pipeline(PolynomialFeatures(2, interaction_only=True, include_bias=False), q)
    frame["A"], frame["Y"] = a, y
    design = PointTreatment(outcome="Y", treatment="A", adjustment=adjustment,
                            cluster="group" if i in (7, 11) else None)
    result = CausalStudy(frame, design=design).identify(ATE(reference=0)).estimate(
        outcome_learner=q, treatment_learner=LogisticRegression(
            C=1 if i in (4, 5, 6, 9) else np.inf, max_iter=1000),
        cross_fit=False, random_state=int(seq.generate_state(1)[0]))
    return result["ate"], bool(i == 10 and not shocks.any())


def summarize(values, truth):
    m = len(values)
    if not m:
        return {"m": 0}
    psi, lo, hi = np.asarray(values).T
    k = int(np.sum((lo <= truth) & (truth <= hi)))
    narrow = int(np.sum(((lo+psi)/2 <= truth) & (truth <= (hi+psi)/2)))
    h = k/m
    bias = float(np.mean(psi - truth))
    sd = float(np.std(psi, ddof=1)) if m > 1 else None
    return dict(m=m, hits=k, coverage=h, mcse=np.sqrt(h*(1-h)/m),
                p=binom.cdf(k, m, .95), bias=bias,
                bias_mcse=sd/np.sqrt(m) if sd else None,
                half_width_hits=narrow, half_width_p=binom.cdf(narrow, m, .95),
                shifted_abs_bias=abs(bias)+10*sd if sd else None)


def run(mode, i):
    base, reps = {"pilot": (20261218, 1), "main": (20261219, 500), "repeat": (20261220, 2000)}[mode]
    truth = {2: .04, 3: .2, 7: .2, 11: .2}.get(i, .25)
    labels, warn, issues = Counter(), Counter(), Counter()
    examples, counts, data = {}, Counter(), {"overall": []}
    start = time.perf_counter()
    for r in range(reps):
        with warnings.catch_warnings(record=True) as log:
            warnings.simplefilter("always")
            try:
                est, no_shock = fit(base, i, r)
                label = str(est.support.label)
                labels[label] += 1
                examples.setdefault(label, str(est.support))
                if est.ci is None or not np.isfinite([est.psi, *est.ci]).all():
                    issues["withheld/nonfinite"] += 1
                else:
                    row = (est.psi, *est.ci)
                    data["overall"].append(row)
                    data.setdefault(label, []).append(row)
                    if no_shock:
                        data.setdefault("no_treated_shock", []).append(row)
                    if label == "supported" and not (row[1] <= truth <= row[2]):
                        classes = {v.category.__name__ for v in log}
                        if not classes - {"FutureWarning", "DeprecationWarning"}:
                            counts["no_substantive_warning"] += 1
                            examples.setdefault("first_silent_miss", [r, *row])
                        if "SparseInfluenceWarning" not in classes:
                            counts["no_sparse_warning"] += 1
                        if not classes:
                            counts["no_warning"] += 1
                    if mode == "pilot":
                        print(i, row, label, flush=True)
            except Exception as exc:
                key = type(exc).__name__
                issues[key] += 1
                examples.setdefault(key, str(exc)[:700])
        warn.update({v.category.__name__ for v in log})
        for v in log:
            examples.setdefault(v.category.__name__, str(v.message)[:500])
        if (r+1) % 100 == 0:
            print(i, r+1, round(time.perf_counter()-start, 2), flush=True)
    out = dict(cell=i, base=base, reps=reps, truth=truth, labels=labels,
               warnings=warn, supported_misses=counts, issues=issues, examples=examples,
               summaries={k: summarize(v, truth) for k, v in data.items()})
    print(i, round(time.perf_counter()-start, 3), json.dumps(out if mode == "pilot" else out["summaries"]), flush=True)
    if mode != "pilot":
        path = Path(__file__).with_name(f"{mode}-{i}.json")
        path.write_text(json.dumps(out, indent=2)+"\n", encoding="utf8")


if __name__ == "__main__":
    mode = sys.argv[1]
    cells = list(map(int, sys.argv[2:]))
    assert mode != "repeat" or cells
    for cell in cells or range(12):
        run(mode, cell)
