"""names lists held by containers / rank_exposures / other entries"""
import warnings; warnings.simplefilter("ignore")
import sys; sys.path.insert(0,'/home/user/cleverly-tmle')
import numpy as np, pandas as pd
import tests.unit.test_settings_ownership as S; globals().update(vars(S))
from tests.unit._settings_ownership_support import _parts
def deepwalk(root):
    seen={}; st=[("",root)]
    while st:
        p,v=st.pop()
        if v is None or isinstance(v,(type,str,int,float,np.generic,bool)) or id(v) in seen or isinstance(v,pd.DataFrame): continue
        seen[id(v)]=p; st+= [(p+s,i) for s,i in _parts(v)]
        for sl in getattr(type(v),'__slots__',()) or ():
            if isinstance(sl,str) and hasattr(v,sl): st.append((p+'.'+sl,getattr(v,sl)))
    return seen
def check(name,handed,res):
    s=deepwalk(res)
    print(name,{k:s[id(v)] for k,v in handed.items() if id(v) in s},flush=True)
W2=list(W); e=TMLE(estimands=["ate"],**_point_settings()); roles={"outcome":"Y","treatment":"A","covariates":W2}
r=e.fit(FRAME,**roles); check('tmle.fit',{'cov':W2,'est':e},r)
from cleverly.data import CausalData
names=list(W); d=CausalData.from_frame(FRAME,outcome="Y",treatment="A",covariates=names); check('CausalData.from_frame',{'names':names},d)
import inspect
nm=list(W); arr=FRAME[list(W)].to_numpy()
print(inspect.signature(CausalData.from_arrays))
try:
    d=CausalData.from_arrays(FRAME.Y.to_numpy(),FRAME.A.to_numpy(),arr,covariate_names=nm); check('from_arrays',{'nm':nm,'arr':arr},d)
except Exception as x: print(x)
nodes={"outcome":"Y","treatment":["A1","A2"],"baseline":["W1","W2"],"time_varying":[[],["L2"]],"censoring":["C1","C2"]}
regs={"always":[1,1],"never":[0,0]}
r=LTMLE(regs,**_panel_settings()).fit(PANEL,**nodes)
check('LTMLE',{**{k:v for k,v in nodes.items() if k!='outcome'},'tv0':nodes['time_varying'][1],'regs':regs,'al':regs['always']},r)
from cleverly import rank_exposures
rng=np.random.default_rng(0); f=FRAME.assign(B=rng.integers(0,2,len(FRAME)))
eng=TMLE(estimands=("ate",),**_point_settings()); c=["A","B"]; w=list(W)
r=rank_exposures(f,outcome="Y",candidates=c,covariates=w,estimator=eng)
check('rank',{'eng':eng,'c':c,'w':w,'l':eng.outcome_learner,'t':eng.treatment_learner},r)
