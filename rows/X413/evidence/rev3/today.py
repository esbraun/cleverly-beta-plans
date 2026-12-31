"""Why today's label is experimental on the round-two laws and on sound ones: reason text by law. python today.py"""
import warnings,re,numpy as np,pandas as pd
from collections import Counter
from cleverly.estimators import TMLE
from sklearn.linear_model import LogisticRegression
warnings.filterwarnings("ignore")
for name,(n,s,p,b,l,t) in {"6490":(3000,.32,.03,.04,.001,.05),"6491":(3000,.32,.03,.04,.04,.04),"6492":(4000,.20,.04,.02,.002,.04),"6495":(3000,.35,.03,.05,.005,.06),"grp2.1":(4000,.021,.015,.05,.05,.85),"grp1":(4000,.01,.02,.05,.05,.85),"grp5":(2000,.05,.03,.1,.1,.5),"grp8":(1200,.08,.02,.1,.1,.7),"good":(2000,.3,.4,.2,.2,.3)}.items():
    for cf in (False,True):
        r=np.random.default_rng(7); c=Counter(); hit=[]
        for i in range(12):
            x=r.binomial(1,s,n); g=np.where(x,p,.5); a=r.binomial(1,g); y=r.binomial(1,np.where(x,np.where(a,t,l),b))
            f=TMLE(cross_fit=cf,estimands=("ey1",),outcome_learner=LogisticRegression(C=1e6),treatment_learner=LogisticRegression(),g_bounds=(.005,.995),random_state=1).fit(pd.DataFrame(dict(X=x,A=a,Y=y)),outcome="Y",treatment="A",covariates=["X"],treatment_probabilities=g).single()
            e=f["ey1"]; c[(e.support.label,re.sub(r"[\d.]+","#",e.support.reason or "")[:230])]+=1
        print(name,cf,c.most_common(2))
