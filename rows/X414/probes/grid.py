"""Replay the review grid serially. Pass before or after and its baseline file. stdout is keyed JSONL."""
import json
import sys
import warnings
from collections import Counter
from itertools import product
from unittest.mock import patch

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from cleverly.sensitivity import missingness as M, omitted_variable as O
from cleverly.validation import _interpretation as I

def expit(x):
    return 1 / (1 + np.exp(-x))

def fit(n,b,y0,cf,miss,w,s):
    r=np.random.default_rng([8,n,int(10*b),int(-10*y0),cf,miss,w,s])
    x=r.normal(size=(n,2))
    a=r.binomial(1,expit(b*x[:,0]))
    y=r.binomial(1,expit(y0+.5*x[:,0]+.5*a)).astype(float)
    if miss:
        y[r.random(n)>expit(1.5+.5*x[:,1])]=np.nan
    data=pd.DataFrame(x,columns=["U","V"]).assign(A=a,Y=y,w=r.uniform(.5,1.5,n))
    opts=dict(outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression(),
              random_state=1,simultaneous=False,cross_fit=cf)
    args=dict(outcome="Y",treatment="A",covariates=["U","V"])
    if miss:
        data["R"]=data.Y.notna().astype(int)
        opts["missingness_learner"]=LogisticRegression()
        args["delta"]="R"
    if w:
        args["weights"]="w"
    return TMLE(estimands=("ate","ey1","rr","att"),**opts).fit(data,**args).single()

def read(result,k,miss):
    if miss:
        target=M._tilt_targets(result)[k]
        return M._tilt_evidence(result,target,directed=False).reading(.26,.95)
    return O._limit_reading(result,k,(),"riesz",.05,.95)

def force(result,k,miss,gate):
    if after:
        with patch.object(I,"_clear_interval",lambda e:gate):
            return read(result,k,miss)
    if miss:
        with patch.object(I,"_reads_supported",lambda s:gate):
            return read(result,k,miss)
    old=I.read_limits
    with patch.object(I,"read_limits",lambda *a,**kw:old(*a,**{**kw,"supported":gate})):
        return read(result,k,miss)

assert sys.argv[1:]==["before"] or (len(sys.argv)==3 and sys.argv[1]=="after")
after=sys.argv[1]=="after"
baseline=iter(open(sys.argv[2])) if after else None
bits=(False,True)
counts=Counter()
for z in product((1200,3000,6000),(.3,1.,2.),(0.,-2.5),bits,bits,bits,(0,1)):
    miss=z[4]
    with warnings.catch_warnings(record=True) as log:
        warnings.simplefilter("always")
        result=fit(*z)
    assert len(result.estimates)==4
    for k,e in sorted(result.estimates.items()):
        actual=read(result,k,miss)
        shown=bool(e.supplies_inference)
        projected=force(result,k,miss,shown and not e.cautions)
        control=force(result,k,miss,shown)
        top=force(result,k,miss,True)
        if after:
            assert actual==projected
        codes=[c.code for c in e.cautions]
        if not miss and control.licensed and not projected.licensed:
            assert "poor_overlap" in codes
        values=[q.licensed for q in (top,actual,projected,control)]
        counts[miss,tuple(values)]+=1
        row=[z,k,shown,codes,float(e.psi),list(e.ci) if shown else None,
                          [m.category.__name__ for m in log],projected.rung,control.rung,values]
        assert actual.rung==("L2" if actual.licensed else "L0")
        if after:
            previous=json.loads(next(baseline))
            previous[-1][1]=previous[-1][2]
            assert previous==json.loads(json.dumps(row)), (z,k)
        print(json.dumps(row))
if after:
    assert next(baseline,None) is None
for m,total,new in [(True,247,229),(False,53,48)]:
    expected=Counter({(False,)*4:576-total,(True,after or not m,True,True):new,
                      (True,not after and not m,False,True):total-new})
    got=Counter({v:n for (flag,v),n in counts.items() if flag==m})
    print("tilt" if m else "bound",got,file=sys.stderr)
    assert got==expected
