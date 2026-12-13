"""X179 p02: learners() contract on cheap fits (P1, P3, P5, P7, P9, P26).

Point MTP (X156 law, logistic nuisances) and a binary-treatment ATE, both with
alternatives={"glm": GLM()} so no default-library refit runs. Checks that the planned refit
counts equal the run's, that no check reports a pass, that a seed reproduces the readings, and
that the call leaves numpy's global RNG, warning filters, open figures and thread limits as found.
Run: python -I p02_contract.py
"""

import os, sys, time, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import _law as L
from sklearn.linear_model import LogisticRegression
from cleverly import CausalStudy, PointTreatment, ModifiedTreatmentPolicy as MTP
from cleverly.interventions import Shift
from cleverly.learners import GLM

try:
    from threadpoolctl import threadpool_info
except Exception:
    threadpool_info = lambda: []


def state():
    return (np.random.get_state()[1][:5].tolist(), len(warnings.filters),
            plt.get_fignums(), [(i.get("internal_api"), i.get("num_threads")) for i in threadpool_info()])


def ate_fit(n=800, seed=4):
    rng = np.random.default_rng(seed)
    w = rng.standard_normal((n, 2))
    a = (rng.uniform(size=n) < 1 / (1 + np.exp(-(0.4 * w[:, 0])))).astype(int)
    y = (rng.uniform(size=n) < 1 / (1 + np.exp(-(-0.2 + 0.5 * a + 0.5 * w[:, 1])))).astype(float)
    f = pd.DataFrame({"W1": w[:, 0], "W2": w[:, 1], "A": a, "Y": y})
    s = CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=["W1", "W2"]))
    lr = LogisticRegression(max_iter=1000)
    from cleverly import ATE
    return s.estimate(ATE(), outcome_learner=lr, treatment_learner=lr, random_state=1)


def mtp_fit(n=500):
    s = CausalStudy(L.draw(n, 21), design=L.design())
    return s.estimate(MTP([Shift(0.5, cap=None)]), **L.learners(), random_state=2)


ALT = {"glm": GLM()}
for label, make in (("ate", ate_fit), ("mtp", mtp_fit)):
    r = make()
    plan = r.diagnostics.learners(plan_only=True, alternatives=ALT)
    planned = {c.name: c.refits for c in plan.checks}
    print(f"[{label}] plan: {planned}")
    before = state()
    t0 = time.time()
    rep = r.diagnostics.learners(alternatives=ALT, random_state=0)
    after = state()
    print(f"[{label}] run {time.time()-t0:.1f}s")
    for c in rep.checks:
        print(f"[{label}]  {c.name}: status={c.status} flagged={getattr(c, 'flagged', 'NA')} "
              f"refits={c.refits} planned={planned.get(c.name)} "
              f"{'MISMATCH' if c.name in planned and c.name != 'drift' and planned[c.name] != c.refits else ''}")
        for f in ("measured", "would_show", "cannot_show"):
            if not getattr(c, f, None):
                print(f"[{label}]   missing {f}")
        txt = (c.reading or "").lower()
        if any(w in txt for w in ("adequate", " pass", "passed", "fine", "ok.")):
            print(f"[{label}]   READING WORDING: {c.reading[:200]}")
    print(f"[{label}] state changed: {before != after} {before if before != after else ''} -> {after if before != after else ''}")
    rep2 = r.diagnostics.learners(alternatives=ALT, random_state=0)
    same = all(a.values == b.values for a, b in zip(rep.checks, rep2.checks))
    print(f"[{label}] reproducible with random_state=0: {same}")
    if not same:
        for a, b in zip(rep.checks, rep2.checks):
            if a.values != b.values:
                print(f"[{label}]   differs: {a.name} {a.values} vs {b.values}")
    try:
        text = str(rep.summary())
        print(f"[{label}] summary ok, {len(text)} chars; 'pass' in text: {'pass' in text.lower()}")
    except Exception as e:
        print(f"[{label}] summary {type(e).__name__}: {e}")
    try:
        n0 = len(plt.get_fignums())
        fig = rep.plot()
        print(f"[{label}] plot -> {type(fig).__name__}; open figures {n0} -> {len(plt.get_fignums())}")
    except Exception as e:
        print(f"[{label}] plot {type(e).__name__}: {str(e)[:200]}")
