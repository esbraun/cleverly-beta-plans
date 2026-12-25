import warnings; warnings.simplefilter("ignore")
import numpy as np,pandas as pd,dataclasses
from cleverly.longitudinal import LTMLE,hazard as H
from cleverly.learners import GLM
g=np.random.default_rng(1); n=1500; W=g.normal(size=n); A=(g.random(n)<1/(1+np.exp(-W))).astype(int); al=np.ones(n,bool); d=dict(W=W,A=A)
for t in (1,2,3):
    e=al&(g.random(n)<.12+.05*A); d[f"Y{t}"]=np.where(al|(t>1),1-(al&~e),np.nan)*1.0; al=al&~e
d['B']=np.where(np.asarray(d['Y1'])==1,np.nan,(g.random(n)<1/(1+np.exp(-W))));d['C']=np.where(np.asarray(d['Y2'])==1,np.nan,(g.random(n)<1/(1+np.exp(-W))))
seen=[]; f0=H.influence
def spy(s,i,h): seen.append((s,i,h)); return f0(s,i,h)
H.influence=spy
try:
    LTMLE({"always":(1,1,1),"never":(0,0,0)},reference="never",survival_model="hazard",n_folds=1,g_bounds=(.2,1.),outcome_learner=GLM(),treatment_learner=GLM(),simultaneous=False).fit(pd.DataFrame(d),outcome=["Y1","Y2","Y3"],treatment=["A","B","C"],time_varying=[[],[],[]],baseline=["W"])
except Exception as ex: print(type(ex).__name__,str(ex)[:300])
if seen:
    s,i,h=seen[-1]; print("weight None",i.weight is None,"inverse",i.inverse.shape)
    a=H._score_terms(s,i,h)[0]; x=np.random.default_rng(2).random(i.inverse.shape)
    b=H._score_terms(s,dataclasses.replace(i,inverse=x),h)[0]; c=H._score_terms(s,dataclasses.replace(i,inverse=i.inverse+x),h)[0]; print("linear in inverse:",np.abs(a+b-c).max(),np.abs(b).max())
