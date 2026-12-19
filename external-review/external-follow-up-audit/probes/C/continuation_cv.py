"""Seeded Workstream C comparisons. No simulation or timing cells."""
import os
for var in ("MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[var] = "1"

import sys
import traceback
import warnings
import numpy as np
import pandas as pd
import cleverly as cl
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

def learner(nested=False):
    steps = [("scale", StandardScaler()), ("model", LogisticRegression())]
    if nested:
        return Pipeline([("inner", Pipeline(steps))])
    return Pipeline(steps)

def check():
    g = np.random.default_rng(101)
    x = g.normal(size=600)
    a = g.binomial(1, 1/(1+np.exp(-.4*x)))
    y = g.binomial(1, 1/(1+np.exp(-.7*x-.5*a)))
    f = pd.DataFrame(dict(x=x,A=a,Y=y,w=1+abs(x),h=np.arange(600)%60))
    baseline = f.copy(deep=True)
    print("source", cl.__file__)
    print("direct weighted nested fit expected OK",
          learner(True).fit(x[:,None],a,inner__model__sample_weight=f.w).classes_)
    for weighted,clustered,cv in [(True,False,True),(True,True,False),(False,True,True),(False,False,False)]:
        design = cl.PointTreatment(outcome="Y",treatment="A",adjustment=("x",),
                     weights="w" if weighted else None,cluster="h" if clustered else None)
        q = cl.CausalStudy(f,design=design).identify(cl.ATE())
        print("weights cluster fold-eval",weighted,clustered,cv,flush=True)
        if cv and weighted:
            print("methods",str(q.available_methods())[:350])
        ref = None
        cases = [("flat",{}),("nested",{}),("screen",dict(screen_treatment=True)),
                 ("screen bare",dict(screen_treatment=True,treatment_learner=LogisticRegression())),
                 ("kept",dict(keep_learners=True)), ("changed seed",dict(random_state=102))]
        if "--parallel" in sys.argv and (weighted,clustered) in [(True,False),(False,True)]:
            cases.append(("two workers", dict(n_jobs=2)))
        for key,opts in cases:
            kw = dict(outcome_learner=learner(), treatment_learner=learner(key=="nested"),
                      n_folds=3,repeats=3,random_state=101,cv_evaluation=cv,
                      threads_per_fit=1,n_jobs=1)
            kw.update(opts)
            with warnings.catch_warnings(record=True) as ws:
                try:
                    result = q.estimate(**kw)
                    e = result["ate"]
                    draws = [d.estimates["ate"] for d in result.repeats]
                    psi = np.array([t.psi for t in draws])
                    se = np.array([t.std_error for t in draws])
                    mid = np.median(psi)
                    adj = np.sqrt(np.median(se**2+(psi-mid)**2))
                    vec = np.r_[e.psi,e.std_error,e.ci,psi,se]
                    if key=="flat":
                        ref = vec
                    print(key, "point,SE,label",e.psi,e.std_error,e.support.label,
                          "vs median,adjusted SE",float(mid),float(adj),
                          "max diff from flat (expect 0 except changed seed or screening)",
                          None if ref is None else float(max(abs(vec-ref))),flush=True)
                except Exception as exc:
                    print(key, type(exc).__name__,str(exc)[:330],flush=True)
                    if key in ("flat","nested","screen"):
                        print([(os.path.basename(t.filename),t.lineno) for t in traceback.extract_tb(exc.__traceback__)[-9:]])
                if ws:
                    print("warnings",sorted({str(w.message)[:100] for w in ws})[:4])
            pd.testing.assert_frame_equal(f,baseline)
    for screening in (False,True):
        try:
            e = q.estimate(outcome_learner=LogisticRegression(),treatment_learner=learner(),
                           screen_treatment=screening,n_folds=3,random_state=101)["ate"]
            print("plain single draw, screen",screening,"expect fit",e.psi)
        except Exception as exc:
            print("plain single draw, screen",screening,"expect fit",type(exc).__name__,str(exc)[:100])
    print("frame unchanged, expected True", f.equals(baseline))

if __name__=="__main__":
    check()
