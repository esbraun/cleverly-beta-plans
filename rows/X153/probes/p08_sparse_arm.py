"""P08: does a C-TMLE fit that reports an interval (strategy="derivative", oat with parametric
models) take the TMLE arm support floor (sparse_arm_plugin) when an arm is sparse? TMLE and
DR-TMLE as controls. Also the derivative path's raw ValueError on non-convergence."""
import sys, warnings; sys.path.insert(0, __file__.rsplit("/", 1)[0]); warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from cleverly import CausalStudy, PointTreatment, ATE, CollaborativeTMLEMethod, TMLEMethod, CrossFitting
from _common import dr_method
IN = CrossFitting(enabled=False)
LB = dict(outcome_learner=LogisticRegression(max_iter=2000), treatment_learner=LogisticRegression(max_iter=2000))
def law(n, rate, seed=0):
    rng = np.random.default_rng(seed); W = rng.normal(size=(n, 4))
    a = rng.binomial(1, expit(np.log(rate / (1 - rate)) + 0.5 * W[:, 0]))
    y = rng.binomial(1, expit(a + W[:, 0] + W[:, 2] - 0.5)).astype(float)
    f = pd.DataFrame(W, columns=["W1", "W2", "W3", "W4"]); f["A"] = a; f["Y"] = y; return f
M = {"tmle": lambda: TMLEMethod(), "tmle_in": lambda: TMLEMethod(cross_fitting=IN),
     "derivative": lambda: CollaborativeTMLEMethod(strategy="derivative"),
     "derivative_in": lambda: CollaborativeTMLEMethod(strategy="derivative", cross_fitting=IN),
     "drtmle": lambda: dr_method()}
for n, rate in ((2000, 0.01), (2000, 0.03), (1500, 0.05)):
    f = law(n, rate); st = CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3", "W4")))
    print(f"n={n} treated={int(f.A.sum())}")
    for k, mk in M.items():
        try:
            r = st.estimate(ATE(), method=mk(), random_state=0, **LB); e = r["ate"]
            st_ = getattr(e, "inference", None) or getattr(e, "status", None)
            print(f"  {k}: psi={e.psi:.4f} label={e.support.label} status={st_} supplies={getattr(e,'supplies_inference',None)}")
        except Exception as ex:
            print(f"  {k}: {type(ex).__module__}.{type(ex).__name__}: {str(ex)[:150]}")
