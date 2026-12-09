"""Path agreement (exact) and API state (C2, C7) on the X152 routes: study API vs TMLE.fit,
n_jobs 1 vs 4, keep_learners, a small max_memory_bytes, save/load, a fixed random_state,
row-order with explicit folds skipped (learner is deterministic logistic, cross_fit=False),
polars and pyarrow inputs, global RNG and warning filters untouched."""
import warnings, tempfile, os, numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
import cleverly
from cleverly import (CausalStudy, PointTreatment, ATE, PopulationAttributableRisk,
    PopulationAttributableFraction, ControlledDirectEffect, NaturalCourseMean)
from cleverly.estimators import TMLE
from _law import *
warnings.simplefilter("ignore")
LR = LogisticRegression(max_iter=1000, tol=1e-10)
miss = draw(1200, 51, missing=True); cde = draw(1200, 52, intermediate=True); kn = draw(1200, 53); kn["p0"] = 1-kn["p1"]
routes = [("missing PAR", miss, dict(missingness="D"), PopulationAttributableRisk(reference=0)),
          ("missing PAF", miss, dict(missingness="D"), PopulationAttributableFraction(reference=0)),
          ("CDE z=1", cde, dict(intermediate="Z"), ControlledDirectEffect(intermediate=1.0)),
          ("known ATE", kn, dict(treatment_probabilities={0: "p0", 1: "p1"}), ATE())]
L = dict(outcome_learner=LR, treatment_learner=LR, missingness_learner=LR, intermediate_learner=LR)
def fit(df, dkw, est, **kw):
    a = dict(L, random_state=3); a.update(kw)
    return CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=COV, **dkw)).identify(est).estimate(**a)
def key(r):
    f = r.to_frame()
    f = f if isinstance(f, pd.DataFrame) else f.to_pandas()
    return (tuple(f.psi), tuple(f.std_err), tuple(f.ci_lower), tuple(f.ci_upper))
for tag, df, dkw, est in routes:
    for cf in (True, False):
        base = fit(df, dkw, est, cross_fit=cf); b = key(base)
        res = {}
        res["repeat same seed"] = key(fit(df, dkw, est, cross_fit=cf)) == b
        res["n_jobs=4"] = key(fit(df, dkw, est, cross_fit=cf, n_jobs=4)) == b
        res["keep_learners"] = key(fit(df, dkw, est, cross_fit=cf, keep_learners=True)) == b
        # max_memory_bytes= is refused on point routes by design (LTMLE, SDR and IPSI only).
        p = os.path.join(tempfile.mkdtemp(), "r"); base.save(p); res["save/load"] = key(cleverly.load(p)) == b
        try:
            import polars as pl
            res["polars"] = key(fit(pl.from_pandas(df), dkw, est, cross_fit=cf)) == b
        except Exception as e: res["polars"] = f"{type(e).__name__}: {str(e)[:80]}"
        try:
            import pyarrow as pa
            res["pyarrow.Table"] = key(fit(pa.Table.from_pandas(df), dkw, est, cross_fit=cf)) == b
        except Exception as e: res["pyarrow.Table"] = f"{type(e).__name__}: {str(e)[:80]}"
        if not cf:
            perm = np.random.default_rng(0).permutation(len(df))
            k2 = key(fit(df.iloc[perm].reset_index(drop=True), dkw, est, cross_fit=False))
            res["row order (in sample)"] = all(np.allclose(x, y, rtol=1e-7, atol=1e-9) for x, y in zip(k2, b))
            dfi = df.copy(); dfi.index = dfi.index * 3 + 7
            res["non-default index"] = key(fit(dfi, dkw, est, cross_fit=False)) == b
        bad = {k: v for k, v in res.items() if v is not True}
        print(f"{tag:12s} cf={cf!s:5s} {'PASS all' if not bad else 'ISSUES ' + str(bad)}")
# study API vs direct engine
r1 = fit(miss, dict(missingness="D"), PopulationAttributableRisk(reference=0), cross_fit=False)
r2 = TMLE(estimands=("par",), cross_fit=False, random_state=3, **{k: v for k, v in L.items() if k != "intermediate_learner"}).fit(miss, outcome="Y", treatment="A", covariates=list(COV), delta="D")
print("study vs TMLE.fit (missing PAR, in sample):", r1.to_frame().psi.iloc[0], r2.to_frame().set_index("estimand").psi.get("par"))
# global state
st0 = np.random.get_state()[1][:3].tolist(); wf0 = list(warnings.filters)
fit(kn, dict(treatment_probabilities={0: "p0", 1: "p1"}), ATE(), cross_fit=True)
print("global RNG untouched:", np.random.get_state()[1][:3].tolist() == st0, "| warning filters untouched:", list(warnings.filters) == wf0)
