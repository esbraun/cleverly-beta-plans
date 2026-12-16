"""X176-F4 one-off equivalence sweep: the coarse tipping search against the dense reference.

30 seeded laws (binary outcome, n = 1,000, GLMs, missingness 15-40%), four calls each: the ate
under a shared tilt, rr under an opposing direction, the ate under mixed magnitudes with the null
set between the curve's extremes (non-monotone), and the ate interval search. The reference is the
test-local copy of the cleverly-tmle 4e57880a dense search in tests/unit/test_tipping_search.py.
Usage (cleverly-tmle F4 worktree on PYTHONPATH, run from its root):
    python <plans>/external-review/library-audit-2026-12-06/evidence/X143/X176-scale/F4/equivalence.py OUT.json
"""
import json, sys, time, warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression

sys.path.insert(0, "tests/unit")
from test_tipping_search import _curve, _dense_reference  # noqa: E402
from cleverly.estimators import TMLE  # noqa: E402
from cleverly.sensitivity import tipping_gamma  # noqa: E402

warnings.simplefilter("ignore")
ex = lambda x: 1 / (1 + np.exp(-x))  # noqa: E731
records = []
for seed in range(100, 130):
    rng = np.random.default_rng(seed)
    n = 1000
    w = rng.standard_normal((n, 2))
    a = rng.binomial(1, ex(0.5 * w[:, 0]))
    effect = rng.uniform(0.2, 1.0)
    y = rng.binomial(1, ex(-0.5 + effect * a + 0.5 * w[:, 1])).astype(float)
    r = rng.binomial(1, ex(rng.uniform(0.4, 1.7) + 0.4 * w[:, 0]))
    df = pd.DataFrame({"W1": w[:, 0], "W2": w[:, 1], "A": a, "Y": np.where(r == 1, y, np.nan), "R": r})
    lr = LogisticRegression()
    fit = TMLE(outcome_learner=lr, treatment_learner=lr, missingness_learner=lr, random_state=0,
               estimands=("ate", "rr")).fit(df, outcome="Y", treatment="A", covariates=["W1", "W2"],
                                            delta="R").single()
    mixed = {1: float(rng.uniform(2.0, 4.0)), 0: float(rng.uniform(0.3, 1.0))}
    curve = _curve(fit, "ate", np.linspace(-8, 8, 129), arm_gamma=mixed)
    mid = float(0.5 * (curve.min() + curve.max()))
    cases = [
        ("ate", 0.0, {}),
        ("rr", 1.0, {"arm_gamma": {1: -1.0, 0: 1.0}}),
        ("ate", mid, {"arm_gamma": mixed}),
        ("ate", 0.0, {"arm_gamma": {1: -1.0, 0: 1.0}, "use_ci": True}),
    ]
    for name, null, kw in cases:
        t0 = time.time()
        ref = _dense_reference(fit, name, null, use_ci=kw.get("use_ci", False), arm_gamma=kw.get("arm_gamma"))
        t1 = time.time()
        new = tipping_gamma(fit, name, null_hypothesis=null, **kw)
        t2 = time.time()
        agree = (ref is None and new is None) or (ref is not None and new is not None and abs(ref - new) <= 2e-4)
        records.append({"seed": seed, "estimand": name, "null": null, "kwargs": str(kw), "reference": ref,
                        "new": new, "agree": bool(agree), "reference_s": round(t1 - t0, 2), "new_s": round(t2 - t1, 2)})
        print(records[-1], flush=True)
json.dump(records, open(sys.argv[1], "w"), indent=1)
print("agree", sum(r["agree"] for r in records), "of", len(records))
