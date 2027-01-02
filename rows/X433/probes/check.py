import csv
import sys
import time
import warnings
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
import cleverly
from cleverly.inference import _hidden as h
from tests.studies.x424 import TMLE, ix, lr

def count():
    root = Path(cleverly.__file__).parents[2] / "tests/canonical/x424"
    rows = list(csv.reader((root / "agreement.csv").open()))[3:]
    row, = [x for x in rows if x[:2] == ["6", "empty"]]
    assert row[2:4] + row[5:7] == ["1480", "1333", "0", "147"]
    print(row, sum(int(x[3]) for x in rows if x[0] == "6"))

def one(j, i):
    rng = np.random.default_rng([433928671, j, i, 53, 16])
    w, a = rng.binomial(1, .5, (2, 2000))
    if j in (0,1):
        w = rng.binomial(1,.10,400)
        a = rng.binomial(1,.25,400)
    cell = (w == 1) & (a == 1)
    r = rng.binomial(1, np.where(cell, [.7,.1][j] if j<2 else .002, .9))
    y = rng.binomial(1, np.array([[.08,.20],[.12,.16]] if j<2 else [[.01,.30],[.05,.01]])[a,w])
    data = pd.DataFrame(dict(W=w,A=a,R=r,Y=np.where(r,y,np.nan)))
    with warnings.catch_warnings(record=True) as ws, patch.object(
        h, "observed_variance", wraps=h.observed_variance
    ) as calls:
        warnings.simplefilter("always")
        fit = TMLE(outcome_learner=ix(), treatment_learner=lr(), missingness_learner=ix(),
                   cross_fit=j!=4, n_folds=5, simultaneous=False, random_state=71,
                   estimands=("ey0","ey_obs","par","paf")).fit(
                       data,outcome="Y",treatment="A",delta="R",covariates=["W"]).single()
    x = fit["paf"]
    call = [c for c in calls.call_args_list if c.kwargs.get("ratio")][-1]
    assert h.observed_variance(*call.args,**call.kwargs)[0] == x._contrast.bound
    curves = [fit[key].influence_curve/len(w) for key in ("ey0","ey_obs")]
    z = h.reference_quantile(x.alpha)
    def raw(b,o):
        return z*np.linalg.norm(-curves[0]/o + b*curves[1]/o**2)
    original = h._ratio_reach
    B,O = fit["ey0"].psi,fit["ey_obs"].psi
    def run(mode):
        def noise(b,o):
            if b.ndim==1:
                return raw(B,O)
            if mode=="truth":
                return raw(.092,.1) if j<2 else raw(.155,.0925)
            if mode=="fixed":
                return raw(B,O)
            return np.array([raw(bi,oi) for bi,oi in zip(b,o)])
        with patch.object(h,"_ratio_reach",lambda *a: original(*a,noise=noise)):
            bound = h.observed_variance(*call.args,**call.kwargs)[0]
        return replace(x,_contrast=replace(x._contrast,bound=bound)).ci
    intervals = [x.ci] + [run(m) for m in ("move","truth","fixed")]
    target = .08 if j<2 else 1-.155/.0925
    if i<2 or (not r[cell].sum() and x.ci[0]>target):
        print(j,i,r[cell].sum(),x.psi,intervals,x.inference,x.support.label,sorted({v.category.__name__ for v in ws}))
    return [j,i,r[cell].sum(),*[int(l<=target<=u) for l,u in intervals],
            *[u-l for l,u in intervals]]

if __name__ == "__main__":
    count()
    start=time.process_time()
    for j in map(int,sys.argv[2:]):
        d=pd.DataFrame([one(j,i) for i in range(int(sys.argv[1]))],
                       columns="j i m base move truth fixed wb wm wt wf".split())
        for sel in (d,d[d.m==0],d[d.m>0]):
            print(j,len(sel),sel.iloc[:,3:7].sum().tolist(),sum(sel.wm>sel.wb),
                  sel.iloc[:,7:].median().tolist(),sel.iloc[:,7:].mean().tolist())
        print("cpu",time.process_time()-start,flush=True)
