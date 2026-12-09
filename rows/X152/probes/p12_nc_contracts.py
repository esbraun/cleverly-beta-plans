"""Missing-outcome natural-course contracts (scope-and-refusals table): each refusal before any
learner (Tripwire learners), each experimental composition labelled."""
import warnings, numpy as np
from sklearn.linear_model import LogisticRegression
from cleverly import CausalStudy, PointTreatment, NaturalCourseMean, PopulationAttributableRisk
from cleverly.methods import TMLEMethod, ModelSpec, CrossFitting, Targeting, Inference
from _law import *
warnings.simplefilter("ignore")
LR = LogisticRegression(max_iter=500)
df = draw(1500, 41, missing=True)
st = CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=COV, missingness="D"))
def m(trip=False, **kw):
    lr = Tripwire() if trip else LR
    cf = kw.pop("cf", CrossFitting()); tg = kw.pop("tg", Targeting()); inf = kw.pop("inf", Inference())
    return TMLEMethod(models=ModelSpec(outcome_learner=lr, treatment_learner=lr, missingness_learner=lr), cross_fitting=cf, targeting=tg, inference=inf)
def go(tag, est, method_or_name, trip=False, **ekw):
    try:
        mm = method_or_name() if callable(method_or_name) else method_or_name
        r = st.identify(est).estimate(mm, **ekw) if not isinstance(mm, str) else st.identify(est).estimate(mm, outcome_learner=Tripwire() if trip else LR, treatment_learner=Tripwire() if trip else LR, missingness_learner=Tripwire() if trip else LR, random_state=1, **ekw)
        print(f"RAN   {tag}: {r.to_frame()[['estimand','support']].to_dict('records')}")
    except Exception as e:
        print(f"RAISE {tag}: {type(e).__name__}: {str(e)[:150]}")
E = NaturalCourseMean(); P_ = PopulationAttributableRisk(reference=0)
go("drtmle refused (tripwire)", E, "drtmle", trip=True)
go("collaborative_tmle par refused (tripwire)", P_, "collaborative_tmle", trip=True)
go("stacked fold targeting refused (tripwire)", E, lambda: m(True, cf=CrossFitting(targeting_scheme="fold")))
go("stacked fold evaluation refused (tripwire)", E, lambda: m(True, cf=CrossFitting(fold_evaluation=True)))
go("stacked n_folds=1 refused", E, lambda: m(True, cf=CrossFitting(n_folds=1)))
go("stacked stratify_by refused", E, lambda: m(True, cf=CrossFitting(stratify_by="treatment")))
go("in-sample repeats=2 refused", E, lambda: m(True, cf=CrossFitting(enabled=False, repeats=2)))
go("linear fluctuation in sample (experimental)", E, lambda: m(cf=CrossFitting(enabled=False), tg=Targeting(fluctuation="linear")))
go("one_step in sample (experimental)", E, lambda: m(cf=CrossFitting(enabled=False), tg=Targeting(algorithm="one_step")))
go("target_weights in sample (experimental)", E, lambda: m(cf=CrossFitting(enabled=False), tg=Targeting(target_weights=True)))
go("one_step stacked (experimental)", P_, lambda: m(tg=Targeting(algorithm="one_step")))
