"""Historical X152 changes, on the original law and seeds retrieved by historical.sh."""
import sys
import warnings

import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from cleverly import CausalStudy, PointTreatment, ControlledDirectEffect, NaturalCourseMean
from cleverly.estimators import TMLE
from _law import COV, draw


class Count(HistGradientBoostingClassifier):
    calls = 0
    def fit(self, X, y, sample_weight=None):
        type(self).calls += 1
        return super().fit(X, y, sample_weight=sample_weight)


def inspect(label, expect, fn):
    print(label, "expect", expect, flush=True)
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        try:
            print("observed", fn())
        except Exception as ex:
            print(type(ex).__name__, str(ex)[:350])
        print("warnings", sorted(set(str(w.message)[:160] for w in seen)), flush=True)


def weighted(cf):
    df = draw(20000, 1)
    df["wt"] = 1.0 + (df.w0 > 0).astype(float)
    ref = np.average(df.Y, weights=df.wt)
    q = CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A",
        adjustment=COV, weights="wt")).identify(NaturalCourseMean())
    args = dict(outcome_learner=Count(), treatment_learner=Count(), cross_fit=cf)
    Count.calls = 0
    plan = q.planned_fits(**args)
    r = q.estimate(**args, random_state=1)
    psi = r.to_frame().psi.iloc[0]
    return plan, Count.calls, ref, psi, psi-ref


def levels(z, value):
    model = LogisticRegression(max_iter=500)
    result = CausalStudy(z, design=PointTreatment(outcome="Y", treatment="A", adjustment=COV,
        intermediate="Z", missingness="D")).identify(
        ControlledDirectEffect(intermediate=value)).estimate(
            outcome_learner=model, treatment_learner=model, intermediate_learner=model,
            missingness_learner=model, random_state=1, cross_fit=False)
    return result.to_frame()[["psi","ci_lower","ci_upper","support"]].to_dict("records")


def missing(mode, cf):
    df = draw(1500, 52, missing=True)
    kwargs = dict(covariates=COV)
    if mode=="strata":
        df["S"] = (df.w0>0).astype(int)
        sel = (df.S==0) & (df.A==0)
        df.loc[sel,"D"] = 0
        df.loc[sel,"Y"] = np.nan
        kwargs.update(covariates=(*COV,"S"), strata=["S"])
    if mode=="weights":
        df["wt"] = np.where((df.A==0) & (df.D==1),0.,1.)
        kwargs.update(weights="wt")
    lr = LogisticRegression(max_iter=500)
    result = TMLE(outcome_learner=lr, treatment_learner=lr, missingness_learner=lr,
        random_state=2, cross_fit=cf, estimands=("ate",), simultaneous=False).fit(
            df,outcome="Y",treatment="A",delta="D",**kwargs).single()
    return [(key,e.psi,e.support.label) for key,e in result.estimates.items()]


np.random.seed(152)
if sys.argv[1]=="p07":
    for cf in [True, False]:
        inspect(("weighted",cf),"zero fits and weighted mean",lambda: weighted(cf))
elif sys.argv[1]=="p09":
    z = draw(4000,31,intermediate=True)
    z["D"] = np.random.default_rng(5).binomial(1,.85,len(z))
    z.loc[z.D==0,"Y"] = np.nan
    for lo,hi in [(4,7),("yes","no")]:
        frame = z.assign(Z=np.where(z.Z==1,hi,lo))
        for truth, level in enumerate((lo,hi,0)):
            inspect((lo,hi,level), "same as original "+str(truth) if truth<2 else "refused",
                    lambda: levels(frame,level))
elif sys.argv[1]=="p16":
    for cf in [False, True]:
        for mode in ["plain","strata","weights"]:
            inspect((mode,cf),"fit" if mode=="plain" else "absent respondents refused",
                    lambda: missing(mode,cf))
else:
    raise ValueError(sys.argv[1])
