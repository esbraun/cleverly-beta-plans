"""X155 p07: input edge cases (C3) on a default direct point riesz_tmle ATE, and unseen
categorical levels in a held-out fold (D4). Prints one outcome per case.
  $PY rows/X155/probes/p07_edges.py
"""
import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly import ATE, CausalStudy, CounterfactualMean, PointTreatment

rng = np.random.default_rng(7)


def law(n=600, treat=None, seed=7):
    r = np.random.default_rng(seed)
    w1, w2 = r.uniform(-1, 1, n), r.uniform(-1, 1, n)
    z = r.binomial(1, 0.5, n).astype(float)
    p = 1 / (1 + np.exp(-(0.8 * w1 - 0.5 * w2))) if treat is None else np.full(n, treat)
    a = r.binomial(1, p)
    y = r.binomial(1, 1 / (1 + np.exp(-(-0.2 + 0.8 * a + w1 * w2 + 0.3 * z))))
    return pd.DataFrame({"Y": y, "A": a, "W1": w1, "W2": w2, "Z": z})


def run(name, frame, adjustment=("W1", "W2", "Z"), estimand=None, learner=None, **kw):
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            eff = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=adjustment)).identify(estimand or ATE())
            res = eff.estimate("riesz_tmle", outcome_learner=learner or LogisticRegression(max_iter=1000), random_state=0, **kw)
            f = res.to_frame().iloc[0]
            out = f"psi={f['psi']:.4f} se={f.get('std_err', float('nan'))} {f['support']}"
        except Exception as exc:  # noqa: BLE001
            out = f"{type(exc).__module__.split('.')[0]}.{type(exc).__name__}: {str(exc)[:150]}"
    kinds = sorted({type(w.message).__name__ for w in caught})
    print(f"{name:30s} {out}  warnings={len(caught)} {kinds}")


base = law()
run("baseline", base)
run("n=8 (below 10 folds)", base.iloc[:8])
run("n=40", law(40))
run("1% treated", law(2000, treat=0.01))
run("5% treated", law(2000, treat=0.05))
sep = base.copy(); sep["A"] = (sep["W1"] > 0).astype(int)
run("perfect separation on W1", sep)
run("constant covariate", base.assign(K=1.0), adjustment=("W1", "W2", "Z", "K"))
run("duplicated covariate", base.assign(W1b=base["W1"]), adjustment=("W1", "W2", "Z", "W1b"))
nan = base.copy(); nan.loc[3, "W1"] = np.nan
run("NaN in covariate", nan)
inf = base.copy(); inf.loc[3, "W1"] = np.inf
run("inf in covariate", inf)
run("all-zero outcome", base.assign(Y=0))
run("string treatment labels", base.assign(A=np.where(base["A"] == 1, "t", "c")), estimand=ATE())
run("boolean treatment", base.assign(A=base["A"].astype(bool)))
cat = base.copy(); cat["G"] = rng.choice(["a", "b", "c"], len(cat)); cat.loc[0, "G"] = "rare"
run("categorical, one rare level", cat, adjustment=("W1", "W2", "G"))
run("pandas categorical", cat.astype({"G": "category"}), adjustment=("W1", "W2", "G"))
cont = base.assign(Y=base["Y"] + rng.normal(0, 1, len(base)))
run("continuous outcome, no bounds", cont, learner=LinearRegression())
run("continuous outcome, q_bounds", cont, learner=LinearRegression(), q_bounds=(float(cont.Y.min()), float(cont.Y.max())))
run("mean of arm 1", base, estimand=CounterfactualMean(1))
run("only continuous (no levels)", base, adjustment=("W1", "W2"))
run("only binary history", base, adjustment=("Z",))
run("5 continuous (p=1025)", base.assign(**{f"V{i}": rng.uniform(size=len(base)) for i in range(3)}), adjustment=("W1", "W2", "V0", "V1", "V2"))
