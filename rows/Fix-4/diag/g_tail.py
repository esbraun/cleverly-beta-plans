"""Fix-4 part (g): decompose the reported curve on the study's largest-SE DRTMLE draws."""
import importlib, sys, warnings
import numpy as np
from sklearn.linear_model import LinearRegression
from cleverly.estimators import DRTMLE
from cleverly.inference import influence_variance
from tests.studies.canonical_drtmle import G_BOUNDS as DRTMLE_G_BOUNDS, ColumnLogistic
from tests.studies.clustered_few_cluster_properties import _seed, draw
from tests.studies.clustered_unequal_cvtmle import tmle_settings
warnings.simplefilter("ignore")
tm = importlib.import_module("cleverly.estimators.tmle")
STASH = {}
_orig = tm.correction_parts
def spy(*a, **k):
    out = _orig(*a, **k); STASH["parts"] = out; STASH["args"] = a; return out
tm.correction_parts = spy
roles = {"outcome": "Y", "treatment": "A", "covariates": ["W1", "W2"], "id": "cluster"}
for sizes, J, rep in [("equal10", 30, 2387), ("equal10", 10, 149), ("unequal_informative", 30, 1120), ("equal10", 30, 7)]:
    frame = draw(sizes, J, _seed(sizes, J, rep))
    s = tmle_settings(n_folds=5, estimands=("ate",), reduced_outcome_learner=LinearRegression(),
        reduced_mechanism_residual_learner=LinearRegression(), reduced_treatment_learner=ColumnLogistic(),
        g_bounds=DRTMLE_G_BOUNDS, reduced_crossfit="foldwise")
    res = DRTMLE(**s).fit(frame, **roles).single()
    e = res["ate"]; cl = np.asarray(frame["cluster"])
    p = STASH["parts"]; arms = sorted(p.d_q)
    dq = p.d_q[arms[1]] - p.d_q[arms[0]]; dg = p.d_g[arms[1]] - p.d_g[arms[0]]
    ic = np.asarray(e.influence_curve)
    red = STASH["args"][3] if False else None
    print(f"{sizes} J={J} rep={rep}: psi {e.psi:.4f} se {e.plugin_std_error:.4f}")
    for nm, v in [("reported", ic), ("D*", ic + dq + dg), ("D*-dQ only", ic + dg), ("D*-dg only", ic + dq)]:
        print(f"   cluster SE of {nm:12s} {np.sqrt(influence_variance(v, cl)):.4f}   max|entry| {np.abs(v).max():.2f}")
    print(f"   max|d_Q| {np.abs(dq).max():.2f}  max|d_g| {np.abs(dg).max():.2f}")
    fl = STASH["args"][2]; rf = fl.reduction.reduced
    for fam in ("qr", "gr1", "gr2"):
        try:
            v = np.asarray(getattr(rf, fam)); print(f"   {fam}: min {v.min():.4g} max {v.max():.4g}")
        except Exception as ex:
            print("   ", fam, type(ex).__name__)
    A = frame["A"].to_numpy(); big = np.argsort(-np.abs(dq))[:3]
    print("   largest d_Q rows: A", A[big], "d_Q", np.round(dq[big], 2))
