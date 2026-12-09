"""P02: C-TMLE strategies on an instrument law: estimate, selection, determinism, planned vs actual fits,
search-work counts, the summary line, and targets ate/rr/or/ey/ey1/ey0 at the default selection_estimand."""
import sys, time, warnings; sys.path.insert(0, __file__.rsplit("/", 1)[0])
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import (CausalStudy, PointTreatment, ATE, RiskRatio, OddsRatio, CounterfactualMean,
                      CollaborativeTMLEMethod, TMLEMethod, CrossFitting)

COUNT = {"fit": 0}
class SpyLR(LogisticRegression):
    def fit(self, X, y, sample_weight=None):
        COUNT["fit"] += 1
        return super().fit(X, y, sample_weight=sample_weight)
class SpyLin(LinearRegression):
    def fit(self, X, y, sample_weight=None):
        COUNT["fit"] += 1
        return super().fit(X, y, sample_weight=sample_weight)

def law(n=1000, seed=0, binary=False):
    rng = np.random.default_rng(seed)
    W = rng.normal(size=(n, 4))
    a = rng.binomial(1, 1 / (1 + np.exp(-(0.5 * W[:, 0] + 2.0 * W[:, 1]))))   # W1 confounder, W2 instrument
    lin = 1.0 * a + 1.0 * W[:, 0] + 1.0 * W[:, 2]                               # W3 outcome-only
    y = rng.binomial(1, 1 / (1 + np.exp(-(lin - 0.5)))) if binary else lin + rng.normal(size=n)
    f = pd.DataFrame(W, columns=["W1", "W2", "W3", "W4"]); f["A"] = a; f["Y"] = y.astype(float)
    return f

frame = law()
st = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3", "W4")))
learn = lambda: dict(outcome_learner=SpyLin(), treatment_learner=SpyLR(max_iter=1000))
IN = CrossFitting(enabled=False)
base = st.estimate(ATE(), method=TMLEMethod(cross_fitting=IN), random_state=0, **learn())
print("ordinary TMLE", base["ate"].psi, base["ate"].std_error, "(truth 1.0)")
strategies = [dict(strategy="greedy"), dict(strategy="ordered"), dict(strategy="ordered", preorder="partial_correlation"),
              dict(strategy="discrete", candidates=(("W1",), ("W1", "W3"), ("W1", "W2", "W3", "W4"))),
              dict(strategy="lasso"), dict(strategy="derivative"), dict(strategy="oat"),
              dict(strategy="greedy", patience=1)]
for kw in strategies:
    m = CollaborativeTMLEMethod(cross_fitting=IN, **kw)
    try:
        plan = st.planned_fits(ATE(), m, random_state=0, **learn())
        planned = getattr(plan, "total", plan)
    except Exception as ex:
        planned = f"{type(ex).__name__}: {str(ex)[:120]}"
    COUNT["fit"] = 0; t0 = time.time()
    try:
        r = st.estimate(ATE(), method=m, random_state=0, **learn())
    except Exception as ex:
        print(kw, "->", type(ex).__name__, str(ex)[:300]); continue
    fits, wall = COUNT["fit"], time.time() - t0
    r2 = st.estimate(ATE(), method=m, random_state=0, **learn())
    sel = r.ctmle_selection
    sel0 = r.ctmle_selection; line = [l for l in str(sel0.summary()).splitlines() if "Search work" in l] if hasattr(sel0, "summary") else ["no summary"]
    try: se = f"{r['ate'].std_error:.4f}"
    except Exception: se = "refused"
    print(kw, f"psi {r['ate'].psi:.4f} se {se} deterministic {r['ate'].psi == r2['ate'].psi} "
          f"fits {fits} planned {planned} wall {wall:.1f}s")
    if sel is not None and hasattr(sel, "selected"):
        print("   selected", sel.selected, "path", sel.path if len(str(sel.path)) < 200 else str(sel.path)[:200],
              "counts", sel.candidate_fits, sel.mechanism_fits, sel.target_solves, "target_names", sel.target_names,
              "stopped_at", sel.stopped_at)
    print("   summary:", line)
print("\n== targets at the default selection_estimand (greedy)")
bfr = law(binary=True)
bst = CausalStudy(bfr, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3", "W4")))
for est in (ATE(), RiskRatio(), OddsRatio(), CounterfactualMean(), CounterfactualMean(treatment=1), CounterfactualMean(treatment=0)):
    try:
        r = bst.estimate(est, method=CollaborativeTMLEMethod(cross_fitting=IN), random_state=0,
                         outcome_learner=LogisticRegression(max_iter=1000), treatment_learner=LogisticRegression(max_iter=1000))
        print(type(est).__name__, getattr(est, "treatment", ""), list(r.estimates)[:3], "selection estimand", r.ctmle_selection.estimand, r.ctmle_selection.target_names)
    except Exception as ex:
        print(type(est).__name__, "->", type(ex).__name__, str(ex)[:200])
