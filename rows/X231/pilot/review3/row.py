"""Can a single row reach the new refusal, and with which learner? eigen of M_i and status."""
import numpy as np,pandas as pd,warnings
from sklearn.linear_model import LogisticRegression
from cleverly.longitudinal import StructuralNestedMean
from cleverly.learners import GLM
import cleverly.longitudinal.structural as S
warnings.simplefilter('ignore');box={};o=S._solve
def sv(st,w): box['s']=st;return o(st,w)
S._solve=sv
rng=np.random.default_rng(1);n=400
W=rng.normal(size=n);A1=rng.binomial(1,.5,n);L2=W+A1+rng.normal(size=n);A2=rng.binomial(1,.5,n);u=rng.normal(size=n)
for near in (1e-6,1e-3):
  C=near*u;C[7]=1
  f=pd.DataFrame(dict(W=W,C=C,A1=A1,L2=L2,A2=A2,Y=L2+A1+A2+rng.normal(size=n)))
  for nm,l in (('GLM',GLM(family="binomial")),('ridge logistic',LogisticRegression())):
    for nf in (1,5):
      box.clear()
      try:
        r=StructuralNestedMean({"a":1,"n":0},reference="n",blip_features={1:["C"],2:[]},outcome_learner=GLM(family="gaussian"),treatment_learner=l,n_folds=nf,random_state=1).fit(f,outcome="Y",treatment=["A1","A2"],baseline=["W","C"],time_varying=[[],["L2"]],family="gaussian")
        z=box['s'].z_res[(1,1)];G=z.T@z;ev=np.einsum('ij,ij->i',z,np.linalg.solve(G,z.T).T).max();m='fits '+list(r.estimates.values())[0].inference+f' largest 1-eig {1-ev:.2e}'
      except Exception as e: m=type(e).__name__+': '+str(e)[:70]
      print(near,nm,nf,m)
