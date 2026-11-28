import warnings; warnings.simplefilter("ignore")
import time, numpy as np
import tests.unit.test_learned_rule_intermediate as T
import importlib; R = importlib.import_module("cleverly.validation.refute")
from cleverly.estimators import TMLE
from sklearn.linear_model import LogisticRegression
n = 2000
frame = T.strong_z_frame(n=n, seed=3)
mean, values = T._strong_z_placebo_values()
print("exact E[Y]", round(mean,4), "theta_z", {k: round(v,4) for k,v in values.items()})
# unadjusted E[Y|Z=z] exact via large draw
big = T.strong_z_frame(n=400000, seed=11)
print("unadjusted E[Y|Z=z] (MC)", {z: round(big.loc[big.Z==z,"Y"].mean(),4) for z in (0.0,1.0)})
t0=time.time()
res = T.fit_cde(frame, interventions=[T.Static(1)])
print("fit secs", round(time.time()-t0,1))
R._REQUEST_RULES = tuple((n_, (lambda r, q: None) if n_=="learned_rule_placebo" else f) for n_, f in R._REQUEST_RULES)
for z in (0.0, 1.0):
    r = res[z]
    # reference: TMLE ey with Z as treatment on W
    t0=time.time()
    ref_fit = TMLE(outcome_learner=T.outcome_learner(), treatment_learner=LogisticRegression(max_iter=1000), n_folds=5, cross_fit=True, cv_evaluation=True, simultaneous=False, random_state=0, estimands=("ey",)).fit(frame, outcome="Y", treatment="Z", covariates=T.COVARIATES)
    names = list(ref_fit.single().estimates) if hasattr(ref_fit,"single") else list(ref_fit.estimates)
    rf = ref_fit.single() if hasattr(ref_fit,"single") else ref_fit
    ey = [k for k in rf.estimates if k.startswith("ey")]
    refval = rf.estimates[ey[int(z)]].psi if len(ey)>1 else None
    print(" z", z, "ref names", ey, "ref", round(refval,4), "secs", round(time.time()-t0,1))
    R_orig = R._placebo_null
    R._placebo_null = lambda result, est, _v=refval: _v
    t0=time.time()
    out = R.refute(r, estimand=T.NAME, tests=("placebo",), n_replicates=20, random_state=1)
    R._placebo_null = R_orig
    test = out.tests[0]
    vals = np.array(test.values); s = vals.std(ddof=1)
    print("   draws mean", round(vals.mean(),4), "sd", round(s,4), "t vs ref", round((vals.mean()-refval)/(s/np.sqrt(len(vals))),2), "t vs EnY", round((vals.mean()-frame.Y.mean())/(s/np.sqrt(len(vals))),2), "t vs unadj", round((vals.mean()-frame.loc[frame.Z==z,'Y'].mean())/(s/np.sqrt(len(vals))),2), "secs", round(time.time()-t0,1), "passed", test.passed)
