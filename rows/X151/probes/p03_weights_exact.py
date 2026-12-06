"""T1 weights (exact, in sample, unpenalized logistic learners, explicit g_bounds):
(a) weights all one == unweighted; (b) w -> c w leaves psi and SE unchanged; (c) integer weights k
== rows duplicated k times (psi; SE differs by design: report it); (d) zero weights == rows
dropped (psi and SE); (e) hand computation: SE^2 == sum((w/mean w * D)^2)/n^2 form, read from the
stored curve; (f) WeightingWarning conditions."""
import warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.datasets import make_binary_outcome
f, _ = make_binary_outcome(n=1500, seed=5)
rng = np.random.default_rng(1)
f["w"] = rng.integers(1, 4, len(f)).astype(float)
LR = lambda: LogisticRegression(penalty=None, max_iter=5000)
def fit(d, w=None, **kw):
    st = CausalStudy(d, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"), weights=w))
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter("always")
        r = st.estimate(ATE(), outcome_learner=LR(), treatment_learner=LR(), cross_fit=False, random_state=0, g_bounds=0.01, **kw)
    return r, [f"{type(x.message).__name__}: {str(x.message)[:120]}" for x in ws if "Weight" in type(x.message).__name__ or "weight" in str(x.message).lower()]
r_u, _ = fit(f)
f["one"] = 1.0; r_1, w1 = fit(f, "one")
print("(a) ones vs none:", r_u["ate"].psi - r_1["ate"].psi, r_u["ate"].std_error - r_1["ate"].std_error, w1)
r_w, ww = fit(f, "w")
f["w7"] = 7.3 * f["w"]; r_7, _ = fit(f, "w7")
print("(b) scale:", r_w["ate"].psi - r_7["ate"].psi, r_w["ate"].std_error / r_7["ate"].std_error - 1)
dup = f.loc[f.index.repeat(f["w"].astype(int))].reset_index(drop=True)
r_d, _ = fit(dup)
print("(c) dup:", r_w["ate"].psi - r_d["ate"].psi, "se weighted", r_w["ate"].std_error, "se dup", r_d["ate"].std_error, "warnings", ww)
f["wz"] = f["w"].where(rng.random(len(f)) > 0.2, 0.0)
r_z, wz = fit(f, "wz")
kept = f[f.wz > 0].reset_index(drop=True); r_k, _ = fit(kept, "wz")
print("(d) zero vs drop:", r_z["ate"].psi - r_k["ate"].psi, r_z["ate"].std_error / r_k["ate"].std_error - 1, wz)
ic = np.asarray(r_w.influence_curves["ate"], float); n = len(f)
print("(e) se^2", r_w["ate"].std_error**2, "var(ic)/n", ic.var(ddof=1) / n, "sum ic^2/n^2", (ic**2).sum() / n**2, "mean ic", ic.mean())
f["wc"] = 1.0; f.loc[:4, "wc"] = 300.0
r_c, wc = fit(f, "wc"); print("(f) concentrated:", wc[:3])
f["wcount"] = rng.integers(1, 50, len(f)).astype(float); r_n, wn = fit(f, "wcount"); print("(f) count-like:", wn[:3])
