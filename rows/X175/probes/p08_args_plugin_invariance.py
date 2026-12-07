"""P08: argument validation, plug-in learner rule, invariances (row/column order, index, dtype, arm relabel)."""
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from cleverly import ATE, CausalStudy, PointTreatment
from _common import guide_fit, ADJ

frame, study, fit = guide_fit()
def attempt(label, f):
    try:
        r = f(); print(label, "->", r)
    except Exception as ex:
        print(label, "->", type(ex).__name__, str(ex)[:220])
s = fit.sensitivity
for kw in [dict(cf_y=-0.1), dict(cf_y=1.01), dict(cf_d=1.0), dict(cf_d=-0.01), dict(rho=1.5), dict(level=0.4), dict(level=1.0), dict(nu2_estimator="foo"), dict(cf_y=float("nan")), dict(cf_d=float("nan")), dict(rho=float("nan")), dict(cf_y=True)]:
    attempt(f"omitted_confounding {kw}", lambda kw=kw: (lambda b: (b.lower, b.upper))(s.omitted_confounding(**kw)))
attempt("contour grid_bounds (1.0, 1.0)", lambda: s.contour(grid_bounds=(1.0, 1.0)).to_frame().shape)
attempt("contour grid_size 1", lambda: s.contour(grid_size=1).to_frame().shape)
attempt("contour grid_size 0", lambda: s.contour(grid_size=0).to_frame().shape)
attempt("estimand unknown", lambda: s.omitted_confounding(estimand="foo"))
# plug-in learner rule
rf = study.estimate(ATE(), outcome_learner=LinearRegression(), treatment_learner=RandomForestClassifier(n_estimators=50, min_samples_leaf=20, random_state=0), cross_fit=False, random_state=1)
b = rf.sensitivity.omitted_confounding(nu2_estimator="plugin")
print("rf plugin point bound", b.lower, b.upper)
attempt("rf plugin ci_lower", lambda: b.ci_lower)
attempt("rf plugin robustness value", lambda: rf.sensitivity.robustness_value(nu2_estimator="plugin"))
cf = study.estimate(ATE(), outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(C=0.5, max_iter=1000), cross_fit=True, q_bounds=(-10, 10), random_state=1)
attempt("cross-fitted L2 logistic plugin limits", lambda: (lambda b: (b.lower, b.ci_lower, b.plugin_mechanism, b.nu2_correction))(cf.sensitivity.omitted_confounding(nu2_estimator="plugin")))
# invariances (in-sample fit, deterministic learners)
def bound_of(df, adj=ADJ, **kw):
    st = CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=adj))
    f = st.estimate(ATE(**kw), outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000), cross_fit=False, random_state=1)
    b = f.sensitivity.omitted_confounding(cf_y=0.05, cf_d=0.05)
    return np.array([f["ate"].psi, b.lower, b.upper, b.ci_lower, b.ci_upper, f.sensitivity.robustness_value()["rv"] if isinstance(f.sensitivity.robustness_value(), dict) else f.sensitivity.robustness_value().rv])
base = bound_of(frame)
perm = np.random.default_rng(0).permutation(len(frame))
print("row order:", np.max(np.abs(bound_of(frame.iloc[perm]) - base)))
print("row order + reset index 1000..:", np.max(np.abs(bound_of(frame.iloc[perm].set_index(pd.RangeIndex(1000, 2000))) - base)))
print("column order:", np.max(np.abs(bound_of(frame[frame.columns[::-1]], adj=ADJ[::-1]) - base)))
f32 = frame.astype({c: "float32" for c in ADJ})
print("float32 covariates:", np.max(np.abs(bound_of(f32) - base)))
flip = frame.assign(A=1 - frame["A"])
fb = bound_of(flip)
print("arm relabel: psi", base[0], fb[0], " bound", base[1:3], fb[1:3], " expect negated & swapped:", np.allclose(fb[1:3], -base[2:0:-1], atol=1e-6))
strs = frame.assign(A=np.where(frame["A"] == 1, "yes", "no"))
attempt("string treatment labels", lambda: bound_of(strs, treatment=None) if False else None)
try:
    st = CausalStudy(strs, design=PointTreatment(outcome="Y", treatment="A", adjustment=ADJ))
    f = st.estimate(ATE(reference="no"), outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000), cross_fit=False, random_state=1)
    bb = f.sensitivity.omitted_confounding(cf_y=0.05, cf_d=0.05); print("string labels bound", bb.lower, bb.upper, "vs", base[1:3])
    sc = f.sensitivity.simulated_confounding(grid=__import__("cleverly").sensitivity.ConfounderStrengthGrid(treatment=(0.0, 0.1), outcome=(0.0, 0.25)), random_state=1)
    print("string labels simulated", [c.estimate for c in sc.cells])
except Exception as ex:
    print("string labels ->", type(ex).__name__, str(ex)[:200])
# small n
_, _, small = guide_fit(n=30)
attempt("n=30 elements", lambda: small.sensitivity.elements().nu2)
