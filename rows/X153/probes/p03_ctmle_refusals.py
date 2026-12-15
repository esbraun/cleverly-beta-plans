"""P03: C-TMLE refusals and argument edges: each must refuse before learner work, with the documented reason."""
import sys, warnings; sys.path.insert(0, __file__.rsplit("/", 1)[0])
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import (CausalStudy, PointTreatment, ATE, CollaborativeTMLEMethod, CrossFitting, IncrementalEffect)
from cleverly.interventions import Incremental
exec(open(__file__.rsplit("/", 1)[0] + "/p02_ctmle_strategies.py").read().split("frame = law()")[0].split("COUNT = ")[0])
COUNT = {"fit": 0}
class SpyLR(LogisticRegression):
    def fit(self, X, y, sample_weight=None):
        COUNT["fit"] += 1; return super().fit(X, y, sample_weight=sample_weight)
def law(n=600, seed=0):
    rng = np.random.default_rng(seed); W = rng.normal(size=(n, 4))
    a = rng.binomial(1, 1 / (1 + np.exp(-(0.5 * W[:, 0] + 2.0 * W[:, 1]))))
    y = 1.0 * a + W[:, 0] + W[:, 2] + rng.normal(size=n)
    f = pd.DataFrame(W, columns=["W1", "W2", "W3", "W4"]); f["A"] = a; f["Y"] = y; f["cl"] = np.arange(n) % 30
    return f
frame = law()
ADJ = ("W1", "W2", "W3", "W4")
st = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=ADJ))
cst = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=ADJ, cluster="cl"))
wst = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=ADJ, treatment_adjustment=("W1", "W2")))
IN = CrossFitting(enabled=False)
def L(): return dict(outcome_learner=LinearRegression(), treatment_learner=SpyLR(max_iter=1000))
def attempt(label, study, est, method, **kw):
    COUNT["fit"] = 0
    try:
        r = study.estimate(est, method=method(), random_state=0, **L(), **kw)
        print(f"{label} -> OK psi={r[list(r.estimates)[0]].psi:.4f} (learner fits {COUNT['fit']})")
        return r
    except Exception as ex:
        print(f"{label} -> {type(ex).__name__} after {COUNT['fit']} treatment fits: {str(ex)[:260]}")
C = CollaborativeTMLEMethod
attempt("cluster greedy", cst, ATE(), lambda: C(cross_fitting=IN))
attempt("cluster derivative", cst, ATE(), lambda: C(cross_fitting=IN, strategy="derivative"))
attempt("cluster oat", cst, ATE(), lambda: C(cross_fitting=IN, strategy="oat"))
print("available_methods cluster:", [m for m in cst.identify(ATE()).available_methods() if "collab" in str(m)] if hasattr(cst.identify(ATE()), "available_methods") else "n/a")
attempt("fold targeting", st, ATE(), lambda: C(cross_fitting=CrossFitting(targeting_scheme="fold", n_folds=5)), q_bounds=(-10, 10))
attempt("fold evaluation", st, ATE(), lambda: C(cross_fitting=CrossFitting(fold_evaluation=True, n_folds=5)), q_bounds=(-10, 10))
attempt("stratify treatment in sample", st, ATE(), lambda: C(cross_fitting=CrossFitting(enabled=False, stratify_by="treatment")))
attempt("stratify treatment oat in sample", st, ATE(), lambda: C(cross_fitting=CrossFitting(enabled=False, stratify_by="treatment"), strategy="oat"))
attempt("cross-fit continuous no q_bounds", st, ATE(), lambda: C(cross_fitting=CrossFitting(n_folds=5)))
attempt("selection_estimand=rr on ATE", st, ATE(), lambda: C(cross_fitting=IN, selection_estimand="rr"))
attempt("incremental", st, IncrementalEffect((Incremental(0.5), Incremental(1.0, name="natural")), reference="natural"), lambda: C(cross_fitting=IN))
attempt("selection_split wrong length", st, ATE(), lambda: C(cross_fitting=IN, selection_split=(0, 1) * 10, selection_folds=2))
sp = tuple(int(i) for i in np.arange(len(frame)) % 3)
attempt("selection_split ok, folds 3", st, ATE(), lambda: C(cross_fitting=IN, selection_split=sp, selection_folds=3))
attempt("selection_split ok, folds 5 (mismatch)", st, ATE(), lambda: C(cross_fitting=IN, selection_split=sp, selection_folds=5))
attempt("selection_split labels 1..3", st, ATE(), lambda: C(cross_fitting=IN, selection_split=tuple(x + 1 for x in sp), selection_folds=3))
attempt("selection_split one fold empty of treated", st, ATE(), lambda: C(cross_fitting=IN, selection_split=tuple(np.where(frame.A.values == 1, 0, sp).astype(int)), selection_folds=3))
attempt("lambdas one penalty", st, ATE(), lambda: C(cross_fitting=IN, strategy="lasso", lambdas=(0.1,)))
attempt("lambdas negative", st, ATE(), lambda: C(cross_fitting=IN, strategy="lasso", lambdas=(0.1, -1.0)))
attempt("lambdas increasing", st, ATE(), lambda: C(cross_fitting=IN, strategy="lasso", lambdas=(0.01, 0.1, 1.0)))
attempt("patience 0", st, ATE(), lambda: C(cross_fitting=IN, patience=0))
attempt("patience True", st, ATE(), lambda: C(cross_fitting=IN, patience=True))
attempt("patience on oat", st, ATE(), lambda: C(cross_fitting=IN, strategy="oat", patience=2))
attempt("selection_folds 1", st, ATE(), lambda: C(cross_fitting=IN, selection_folds=1))
attempt("selection_folds 600", st, ATE(), lambda: C(cross_fitting=IN, selection_folds=600))
attempt("selection_inner_folds 1", st, ATE(), lambda: C(cross_fitting=IN, selection_inner_folds=1))
attempt("unknown strategy", st, ATE(), lambda: C(cross_fitting=IN, strategy="greedyy"))
attempt("ordering missing covariate", st, ATE(), lambda: C(cross_fitting=IN, strategy="ordered", ordering=("W1", "W2")))
attempt("ordering unknown name", st, ATE(), lambda: C(cross_fitting=IN, strategy="ordered", ordering=("W1", "W2", "W3", "W9")))
attempt("ordering duplicate", st, ATE(), lambda: C(cross_fitting=IN, strategy="ordered", ordering=("W1", "W1", "W2", "W3", "W4")))
attempt("candidates empty", st, ATE(), lambda: C(cross_fitting=IN, strategy="discrete", candidates=()))
attempt("candidates unknown", st, ATE(), lambda: C(cross_fitting=IN, strategy="discrete", candidates=(("W9",),)))
attempt("candidates duplicate set", st, ATE(), lambda: C(cross_fitting=IN, strategy="discrete", candidates=(("W1",), ("W1",))))
attempt("preorder on greedy", st, ATE(), lambda: C(cross_fitting=IN, strategy="greedy", preorder="logistic"))
attempt("oat_design on greedy", st, ATE(), lambda: C(cross_fitting=IN, strategy="greedy", oat_design="shared"))
attempt("oat with treatment_adjustment", wst, ATE(), lambda: C(cross_fitting=IN, strategy="oat"))
attempt("greedy with treatment_adjustment", wst, ATE(), lambda: C(cross_fitting=IN))
attempt("loss unknown", st, ATE(), lambda: C(cross_fitting=IN, loss="hinge"))
attempt("repeats=2 greedy", st, ATE(), lambda: C(cross_fitting=CrossFitting(n_folds=5, repeats=2)), q_bounds=(-10, 10))
attempt("n_bootstrap greedy", st, ATE(), lambda: C(cross_fitting=IN), n_bootstrap=20)
