"""More routes: other estimators, a working model, separable effects, the band's covariance. routes2.py name"""
from common import *; import sys, cleverly.interventions
import cleverly.longitudinal as L
from cleverly.msm import MSM
import routes_data as R
d, ds, late = R.d, R.ds, R.late
CAUSES = {c: [f"{c}1", f"{c}2"] for c in "PQ"}; ANY = ["E1", "E2"]
def go(cls, reg, df, outcome=CAUSES, tv=None, **k):
    kw = dict(reference="ctl", horizons=[1, 2], treatment_learner=LogisticRegression()); kw.update(k)
    kw = {a: b for a, b in kw.items() if b is not None}
    return cls(reg, **kw).fit(df, outcome=outcome, treatment="A", baseline=["W"], **({"time_varying": tv} if tv else {}))
one = {"one": 1, "ctl": 0}; it = dict(n_folds=1, outcome_learner=T2(), pseudo_learner=LinearRegression())
sat = MSM(design=lambda p, h, x: np.column_stack([np.full(len(x), float(p == "ctl")), np.full(len(x), float(p != "ctl"))]), terms=("ctl", "all fail"), design_kind="known")
trend = MSM(design=lambda p, h, x: np.column_stack([np.ones(len(x)), np.full(len(x), float(p != "ctl"))]), terms=("one", "slope"), design_kind="known")
CASES = {
 "late hazard": lambda o: go(LTMLE, REG, late, o, tv=[[], ["L"]], survival_model="hazard", targeting="one_step", **it),
 "policy_weighted": lambda o: go(LTMLE, REG, d, o, variance="policy_weighted", simultaneous=False, **it),
 "IPW": lambda o: go(L.SequentialIPW, REG, d, o, reference=None, n_folds=1),
 "gcomp": lambda o: go(L.SequentialGComputation, REG, d, o, outcome_learner=T2(), pseudo_learner=LinearRegression(), n_folds=1, treatment_learner=None),
 "gformula": lambda o: go(L.ParametricGFormula, one, ds, o, outcome_learner=None, treatment_learner=None),
 "CTMLE": lambda o: go(L.SurvivalCTMLE, one, ds, o, outcome_learner=T2(), n_folds=1, treatment_learner=None),
 "DRTMLE": lambda o: go(L.SurvivalDRTMLE, one, ds, o, outcome_learner=T2(), n_folds=1),
 "msm saturated": lambda o: go(LTMLE, REG, d, o, msm=sat, horizons=[2], reference=None, **it),
 "msm saturated hazard": lambda o: go(LTMLE, REG, d, o, msm=sat, horizons=[2], reference=None, survival_model="hazard", targeting="one_step", n_folds=1, outcome_learner=T2()),
 "msm trend": lambda o: go(LTMLE, REG, d, o, msm=trend, horizons=[2], reference=None, **it),
 "separable": lambda o: go(LTMLE, {**one, "split": L.Separable(arms={"P": 1, "Q": 0}, first="P")}, ds, o, survival_model="hazard", targeting="one_step", n_folds=1, outcome_learner=T2()),
 "IPSI": lambda o: go(IPSI, {"tilt": cleverly.interventions.Incremental(2.0), "same": cleverly.interventions.Incremental(1.0)}, R.everyone, o, reference="same", **it),
 "bootstrap": lambda o: go(LTMLE, REG, d, o, n_bootstrap=40, random_state=1, **it),
}
name = sys.argv[1]
for tag, o in (("causes", CAUSES), ("any event", ANY)):
    try: r = CASES[name](o)
    except Exception as x: print(f"== {name} | {tag}: {type(x).__name__} {str(x)[:300]}"); continue
    print(f"== {name} | {tag} converged {r.converged}")
    es = {k: e for k, e in r.estimates.items() if "t=1" not in k}
    if tag == "any event":
        for k, e in es.items(): print("  ", k, line(e), "" if e.bootstrap is None else ("boot", getattr(e.bootstrap, "ci_lower", None), getattr(e.bootstrap, "withheld_reason", None)))
        continue
    if "msm" not in name:
        print(r.incidence_total().to_string(header=False))
    for k, e in es.items():
        if ", P @" in k or "P]" in k or "P " in k:
            q = k.replace("P", "Q", 1) if "msm" not in name else k.replace("P", "Q")
            print("  ", k, line(e))
            if q in es: print("     - Q:", line(r.contrast(lambda x: x[0] - x[1], [k, q])))
            if q in es: t = r.contrast(lambda x: x[0] + x[1], [k, q], scale="level"); print("     + Q:", line(t), "" if t.bootstrap is None else ("boot", t.bootstrap.ci_lower if hasattr(t.bootstrap, "ci_lower") else t.bootstrap))
    if "msm" in name: print("  ", list(es))
