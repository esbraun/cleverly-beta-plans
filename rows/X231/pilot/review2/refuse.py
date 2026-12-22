"""Which refusal fires today for a feature carried by one row / one cluster?"""
import numpy as np,pandas as pd,warnings
from cleverly.longitudinal import StructuralNestedMean
from cleverly.learners import GLM
import cleverly.longitudinal.structural as S
warnings.simplefilter('ignore');box={}
o=S._solve
def sv(stage,w): r=o(stage,w);box['s']=(stage,r);return r
S._solve=sv
rng=np.random.default_rng(1);n=400;J=40;cl=np.repeat(np.arange(J),10)
W=rng.normal(size=n);A1=rng.binomial(1,.5,n);L2=W+A1+rng.normal(size=n);A2=rng.binomial(1,.5,n)
for who in ('row','cluster'):
  for near in (0,1e-6,1e-3):
    c=(near*rng.normal(size=n));
    if who=='row': c[7]=1.
    else: c[cl==3]=1.
    f=pd.DataFrame(dict(W=W,C=c,A1=A1,L2=L2,A2=A2,Y=L2+A1+A2+rng.normal(size=n),id=cl))
    for nf in (1,5):
      box.clear()
      try:
        r=StructuralNestedMean({"a":1,"n":0},reference="n",blip_features={1:["C"],2:[]},outcome_learner=GLM(family="gaussian"),treatment_learner=GLM(family="binomial"),n_folds=nf,random_state=1).fit(f,outcome="Y",treatment=["A1","A2"],baseline=["W","C"],time_varying=[[],["L2"]],family="gaussian",**({'id':'id'} if who=='cluster' else {}))
        m='fits, status '+list(r.estimates.values())[0].inference
      except Exception as e: m=type(e).__name__+': '+str(e)[:170]
      if 's' in box:
        st,_=box['s'];z=st.z_res[(1,1)];G=z.T@z
        gs=[z[[i]].T@z[[i]] for i in range(n)] if who=='row' else [z[cl==g].T@z[cl==g] for g in range(J)]
        m+=f" | largest eig M {max(np.linalg.eigvals(np.linalg.solve(G,g)).real.max() for g in gs):.10f}"
      print(who,'near',near,'n_folds',nf,m)
