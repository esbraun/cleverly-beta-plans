"""R14, R15: keep_fits=False parity; rank_exposures_plan against counted learner fits
(cross-fitted, a 3-level candidate, missing outcomes)."""

import warnings

import numpy as np
import sklearn.linear_model as lm

counts = {"n": 0}
for cls in (lm.LinearRegression, lm.LogisticRegression):
    orig = cls.fit
    def wrapped(self, *a, _o=orig, **k):
        counts["n"] += 1
        return _o(self, *a, **k)
    cls.fit = wrapped

from _common import exposures_frame, table, tmle  # noqa: E402
from cleverly import rank_exposures, rank_exposures_plan  # noqa: E402

warnings.simplefilter("ignore")
f = exposures_frame(n=600, m=3, seed=4, effects=[0.3, 0.0, 0.1])
f["L3"] = np.random.default_rng(3).integers(0, 3, len(f))
KW = dict(outcome="Y", candidates=("X0", "X1", "X2", "L3"), covariates=("W1", "W2"))
for cross in (False, True):
    a = rank_exposures(f, estimator=tmle(cross_fit=cross), **KW)
    b = rank_exposures(f, estimator=tmle(cross_fit=cross), keep_fits=False, **KW)
    ta, tb = table(a), table(b)
    print(f"cross_fit={cross} keep_fits parity: tables equal {ta.equals(tb)}; frames equal "
          f"{a.to_frame().equals(b.to_frame())}")
    sa, sb = str(a.summary()), str(b.summary())
    print("  summaries equal:", sa == sb)
    for attr in ("fits", "diagnostics", "sensitivity"):
        try:
            getattr(b, attr)
            out = "no refusal"
        except Exception as e:  # noqa: BLE001
            out = type(e).__name__
        print(f"  keep_fits=False .{attr}: {out}")
    counts["n"] = 0
    plan = rank_exposures_plan(f, estimator=tmle(cross_fit=cross), **KW)
    planned, n0 = int(plan.total_fits), counts["n"]
    counts["n"] = 0
    rank_exposures(f, estimator=tmle(cross_fit=cross), keep_fits=False, **KW)
    print(f"  plan fit calls {n0} (must be 0); planned {planned}; counted {counts['n']}; notes: "
          f"{[str(x)[:100] for x in getattr(plan, 'notes', ())]}")
# missing outcome
g = f.copy()
rng = np.random.default_rng(9)
g["R"] = rng.binomial(1, 0.85, len(g))
g.loc[g.R == 0, "Y"] = np.nan
try:
    counts["n"] = 0
    plan = rank_exposures_plan(g, estimator=tmle(cross_fit=False), delta="R", **KW)
    counts["n"] = 0
    rank_exposures(g, estimator=tmle(cross_fit=False), delta="R", keep_fits=False, **KW)
    print(f"missing outcome: planned {plan.total_fits} counted {counts['n']}")
except Exception as e:  # noqa: BLE001
    print("missing outcome:", type(e).__name__, str(e)[:200])
print(plan)
