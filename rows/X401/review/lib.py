"""Emulates plan rev 1 on BASE: which shown working-model coefficients it withholds."""
import sys,warnings
import numpy as np, pandas as pd
from check import SDR,IPSI,MSM,LinearRegression,LogisticRegression
from cleverly._model_scope import _row_support
from cleverly.longitudinal.sequential import constant_nodes, constant_target
def hits(res, both=False):
    """{term: {(plan,horizon,visit,endpoint)}}"""
    out={}
    for m in res.msm_fits:
        x=np.asarray(m.model.design); fits=m.fits
        g,loaded,failed=_row_support(x,fits[0].obs_weights,m.model.weights,np.ones(x.shape[:2]))
        for j,t in enumerate(m.model.terms):
            s=set()
            for k,f in enumerate(fits):
                if not(failed[j] or loaded[:,k,j].any()): continue
                for st in f.steps:
                    y=st.pseudo_outcome if st.regression_target is None else st.regression_target
                    c=constant_target(y,st.trained_on&(f.obs_weights>0))
                    if c==0 or (both and c==1): s.add((f.regimen.label,f.horizon,st.time,c))
            out[f"msm_regimen[{t}]"]=s
    return out
