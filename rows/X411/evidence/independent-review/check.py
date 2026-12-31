import numpy as np,pandas as pd,warnings
from sklearn.linear_model import LogisticRegression as LR
from cleverly.estimators import TMLE
warnings.filterwarnings("ignore")
r=np.random.default_rng([4111,2]);n=1200
x=r.binomial(1,.08,n); a=r.binomial(1,np.where(x,.01,.5)); y=r.binomial(1,.1+.55*x*a)
q=LR(C=1e6).fit(np.c_[a,x],y)
p=q.predict_proba([[0,0],[0,1],[1,0],[1,1]])[:,1]
print(p,x.mean(),flush=True)
for stress in [False, True]:
 if stress:p[3]=.65
 t=p[2]*(1-x.mean())+p[3]*x.mean()
 b=[]
 for i in range(400):
  r=np.random.default_rng([4112,i]); z=r.choice(x,n);g=np.where(z,.01,.5); a=r.binomial(1,g);y=r.binomial(1,p[2*a+z])
  d=pd.DataFrame(dict(A=a,Y=y,X=z))
  e=TMLE(cross_fit=False,estimands=("ey1",),outcome_learner=LR(C=1e6),treatment_learner=LR(C=1e6),g_bounds=(.005,.995),random_state=i).fit(d,outcome="Y",treatment="A",covariates=["X"],treatment_probabilities=g).single()["ey1"]
  b.append([e.ci[0]<=t<=e.ci[1],e.support.label=="supported"])
 b=np.array(b)
 print(stress,t,b.sum(0),b[b[:,1],0].sum(),flush=True)
