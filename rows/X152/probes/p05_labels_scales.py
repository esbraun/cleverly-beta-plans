"""C5 support labels and interval scales of X152 compositions (L0-like logistic learners;
an adaptive learner (HistGradientBoosting) for the B2 / in-sample paths)."""
import warnings, numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from cleverly import (CausalStudy, PointTreatment, ATE, ATT, RiskRatio, NaturalCourseMean,
    PopulationAttributableRisk, PopulationAttributableFraction, ControlledDirectEffect, CounterfactualMean)
from _law import *
warnings.simplefilter("ignore")
LR = LogisticRegression(max_iter=500); HGB = HistGradientBoostingClassifier(max_iter=30)
base = draw(1500, 1); base["p0"] = 1-base["p1"]
miss = draw(1500, 2, missing=True); cde = draw(1500, 3, intermediate=True); cde["p0"] = 1-cde["p1"]
miss["p0"] = 1-miss["p1"]
def show(tag, df, dkw, est, **kw):
    try:
        st = CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=COV, **dkw))
        args = dict(outcome_learner=LR, treatment_learner=LR, missingness_learner=LR, intermediate_learner=LR, random_state=1); args.update(kw)
        r = st.identify(est).estimate(**args)
        fr = r.to_frame()
        cols = [c for c in ("estimand", "psi", "support", "interval_scale") if c in fr]
        for rec in fr[cols].to_dict("records"): print(f"{tag:45s}", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in rec.items()})
    except Exception as e:
        print(f"{tag:45s} RAISE {type(e).__name__}: {str(e)[:200]}")
K = dict(treatment_probabilities={0: "p0", 1: "p1"})
for cf in (True, False):
    s = f"cf={cf}"
    show(f"ey_obs complete {s}", base, {}, NaturalCourseMean(), cross_fit=cf)
    show(f"ey_obs missing {s}", miss, dict(missingness="D"), NaturalCourseMean(), cross_fit=cf)
    show(f"par missing {s}", miss, dict(missingness="D"), PopulationAttributableRisk(reference=0), cross_fit=cf)
    show(f"paf missing {s}", miss, dict(missingness="D"), PopulationAttributableFraction(reference=0), cross_fit=cf)
    show(f"par complete {s}", base, {}, PopulationAttributableRisk(reference=0), cross_fit=cf)
    show(f"paf complete {s}", base, {}, PopulationAttributableFraction(reference=0), cross_fit=cf)
    show(f"ATE missing {s}", miss, dict(missingness="D"), ATE(), cross_fit=cf)
    show(f"CDE z=1 {s}", cde, dict(intermediate="Z"), ControlledDirectEffect(intermediate=1.0), cross_fit=cf)
    show(f"CDE RR z=1 {s}", cde, dict(intermediate="Z"), ControlledDirectEffect(intermediate=1.0, contrast=RiskRatio()), cross_fit=cf)
    show(f"known ATE {s}", base, K, ATE(), cross_fit=cf)
    show(f"known ATE HGB-Q {s}", base, K, ATE(), cross_fit=cf, outcome_learner=HGB)
    show(f"known par {s}", base, K, PopulationAttributableRisk(reference=0), cross_fit=cf)
    show(f"known missing ATE {s}", miss, dict(missingness="D", **K), ATE(), cross_fit=cf)
    show(f"known CDE {s}", cde, dict(intermediate="Z", **K), ControlledDirectEffect(intermediate=1.0), cross_fit=cf)
    show(f"known ATT known_score {s}", base, K, ATT(), cross_fit=cf, conditional_form="known_score")
show("par missing weighted stacked (doc: experimental)", miss.assign(wt=1+0.5*(miss.w0 > 0)), dict(missingness="D", weights="wt"), PopulationAttributableRisk(reference=0), cross_fit=True)
show("par missing bootstrap (doc: experimental)", miss, dict(missingness="D"), PopulationAttributableRisk(reference=0), cross_fit=False, n_bootstrap=30)
show("ey_obs missing repeats=2 (doc: experimental)", miss, dict(missingness="D"), PopulationAttributableRisk(reference=0), cross_fit=True, repeats=2)
show("ey_obs missing HGB in sample (B2?)", miss, dict(missingness="D"), NaturalCourseMean(), cross_fit=False, outcome_learner=HGB, missingness_learner=HGB)
show("CDE HGB in sample (B2?)", cde, dict(intermediate="Z"), ControlledDirectEffect(intermediate=1.0), cross_fit=False, outcome_learner=HGB, intermediate_learner=HGB, treatment_learner=HGB)
show("CDE z=0.5 (not evidenced)", cde, dict(intermediate="Z"), ControlledDirectEffect(intermediate=0.5), cross_fit=False)
show("CDE z=2 (unobserved level)", cde, dict(intermediate="Z"), ControlledDirectEffect(intermediate=2.0), cross_fit=False)
