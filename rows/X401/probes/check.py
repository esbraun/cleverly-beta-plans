"""Run from the row with the lean library on PYTHONPATH."""
from time import process_time
import warnings
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.longitudinal import SDR, IPSI, LTMLE, DynamicRegimen
from cleverly.interventions import Incremental
from cleverly.msm import MSM


def sample(i, first=False, weighted=False, n=600, rare=.01, common=.2, share=.5):
    r = np.random.default_rng([0xF401DA81, 0xBC481E23, i, 718243])
    w = r.integers(2, size=n)
    a = (r.random(n) < share).astype(int)
    wt = (r.random(n) >= .2) if weighted else np.ones(n)
    p = np.where(a, rare, .2)
    q = np.where(a, common, .2)
    y = r.random(n) < (p if first else q)
    z = y | (r.random(n) < (q if first else p))
    return pd.DataFrame(dict(W=w, A=a, B=np.where(y, np.nan, r.integers(2, size=n)), wt=wt*1., Y1=y*1., Y2=z*1.))


def exposed(d, first=False, hidden=False):
    rows = (d.A == 1) & (first | (d.Y1 == 0))
    live = rows & (d.wt > 0)
    event = d.Y1 if first else d.Y2
    return (live.any() and not event[live].any()
            and (not hidden or event[rows].any())
            and d.Y2[(d.A == 1) & (d.wt > 0)].nunique() == 2)


def design(label, horizon, frame):
    return np.column_stack((np.ones(len(frame)), np.full(len(frame), float(label == "a"))))


def fit(d, cls, msm=True, tilt=False, folds=1, **kw):
    model = MSM(design=kw.pop("basis",design), terms=("intercept", "a"), design_kind="known")
    plans = {"a": 1, "b": 0}
    treatment = "A"
    if "late" in d:
        if "both" in d:
            plans = [DynamicRegimen(k,(v,1)) for k,v in plans.items()]
        treatment = ["A", "B"]
    if cls is IPSI:
        treatment = ["A", "B"]
        plans = [DynamicRegimen(k, (v, Incremental(2. if tilt else 1.)))
                 for k,v in plans.items()]
    return cls(plans,
               msm=model if msm else None, reference=None if msm else "b",
               simultaneous=False, n_folds=folds, random_state=17401631,
               outcome_learner=LogisticRegression(), pseudo_learner=LinearRegression(),
               treatment_learner=LogisticRegression(), horizons=[2], **kw).fit(
                   d, outcome=["Y1","Y2"], treatment=treatment, baseline=["W"],
                   **({} if d.wt.eq(1).all() else {"weights": "wt"}))


def read(d, cls, verbose=False, **kw):
    with warnings.catch_warnings(record=True) as log:
        warnings.simplefilter("always")
        try:
            res = fit(d, cls, **kw)
        except Exception as exc:
            if verbose:
                print(type(exc).__name__, str(exc)[:240])
            return (type(exc).__name__,)
        if verbose:
            for k,e in res.estimates.items():
                print(k, e.psi, e.inference, e.support.label,
                      e.ci if e.inference == "influence_curve" else "-")
            print([str(x.message)[:130] for x in log])
        return tuple(e.inference for e in res.estimates.values())


if __name__ == "__main__":
    start = process_time()
    for first, weighted in [(False,False),(False,True),(True,False)]:
        for i in range(1000):
            d = sample(i,first,weighted)
            if exposed(d,first,weighted):
                break
        else:
            raise AssertionError
        for x in ([d,d[d.wt>0].reset_index(drop=True)] if weighted else [d]):
            print("first",first,"weighted",weighted,i,len(x))
            for cls in (SDR,IPSI,LTMLE):
                print(cls.__name__)
                read(x,cls,True)
            print("IPSI tilt")
            read(x,IPSI,True,tilt=True)
            print("SDR direct")
            read(x,SDR,True,msm=False)
    print("CPU seconds",process_time()-start)
