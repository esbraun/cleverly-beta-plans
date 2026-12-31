from time import process_time
import warnings
import numpy as np
from tests.unit.test_few_folds import (_frame,_fit,_columns,_estimator,TMLE,LTMLE,GLM,BlipProjection)
from cleverly.estimators.serialize import dumps,loads
from cleverly.longitudinal.estimator import longitudinal_truncation_curve
from view import view

def cases():
    for label in ("cluster","zero","constant","units","scaled","group","even","limit"):
        frame = _frame()
        extra={}
        options=dict(n_folds=5,repeats=3)
        if label=="cluster":
            extra["id"]="few"
            options["n_folds"]=10
        if label=="zero":
            frame["wt"]=(np.arange(len(frame))%4!=0).astype(float)
            extra["weights"]="wt"
        if label=="constant":
            frame["Y"]=0
        if label=="group":
            frame["group"]=np.arange(len(frame))%12
            extra["id"]="group"
        if label in ("units","scaled"):
            scale=1 if label=="units" else 1000
            options["q_bounds"]=(-6*scale,6*scale)
            frame["Y"]=scale*(_frame().Y+frame.W)
        if label=="even":
            options["repeats"]=2
        if label=="limit":
            options.update(n_folds=2,repeats=1)
        try:
            f=_estimator(TMLE,**options).fit(frame,**_columns(TMLE,**extra)).single()
        except Exception as ex:
            print(label,type(ex).__name__,str(ex)[:125])
            continue
        print(label,[r.folds.n_folds for r in f.repeats],[view(r)["ate"].psi for r in f.repeats],
              f["ate"].inference,f["ate"].supplies_inference,dict(f.repeat_spread()))
    for k in (2,5):
        b=BlipProjection(outcome_learner=GLM(), treatment_learner=GLM(), n_folds=k, random_state=0).fit(
            _frame(), **_columns(LTMLE))
        b=loads(dumps(b))
        for r in [b.node_fit(1),b.node_fits[:1][0],b.node_fits.slim[0]]:
            e=next(iter(r.estimates.values()))
            print("node",k,e.psi,e.ci,e.support.label,e.pvalue)
    f=TMLE(estimands=("ey1","ey0"),n_folds=2,repeats=3,outcome_learner=GLM(),
           treatment_learner=GLM(),random_state=0,simultaneous=False).fit(_frame(),**_columns(TMLE)).single()
    def scores(g):
        return [g.ratio("ey1","ey0").psi,g.contrast(lambda p:p[0]-p[1],("ey1","ey0")).psi,
                *g.covariance().ravel()]
    before=scores(f)
    for r in f.repeats:
        view(r).clear()
    g=loads(dumps(f))
    h=g.estimator.refit(g.data,frozen_folds=tuple(r.folds for r in g.repeats),frozen_seeds=tuple(r.seed for r in g.repeats))
    if hasattr(h,"single"): h=h.single()
    print("derived",before, np.max(np.abs(np.array(before)-scores(g))),np.max(np.abs(np.array(before)-scores(h))))
    l=_fit(LTMLE,n_folds=2,repeats=3)
    print("replay",type(longitudinal_truncation_curve(loads(dumps(l)),[.01,.05])).__name__)

if __name__=="__main__":
    t=process_time()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        cases()
    print("cpu",process_time()-t)
