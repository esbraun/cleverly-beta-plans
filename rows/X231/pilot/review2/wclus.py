"""Actual weighted, clustered fit: which centring does the reported variance use?"""
import numpy as np,pandas as pd,warnings
from cleverly.longitudinal import StructuralNestedMean
from cleverly.learners import GLM
from cleverly.inference.cluster import influence_variance,_centring_shares
warnings.simplefilter('ignore')
rng=np.random.default_rng(1);J=45;sz=np.r_[np.full(40,20),np.full(5,80)];cl=np.repeat(np.arange(J),sz);n=len(cl)
W=rng.normal(size=n);A1=rng.binomial(1,.5,n);L2=W+A1+rng.normal(size=n);A2=rng.binomial(1,.5,n)
f=pd.DataFrame(dict(W=W,A1=A1,L2=L2,A2=A2,Y=L2+A1+A2+rng.normal(size=J)[cl]+rng.normal(size=n),id=cl,w=np.exp(.8*rng.normal(size=J))[cl]))
for wt in (None,'w'):
    r=StructuralNestedMean({"a":1,"n":0},reference="n",outcome_learner=GLM(family="gaussian"),treatment_learner=GLM(family="binomial"),n_folds=5,random_state=1).fit(f,outcome="Y",treatment=["A1","A2"],baseline=["W"],time_varying=[[],["L2"]],family="gaussian",id="id",**({} if wt is None else {'weights':wt}))
    k=[x for x in r.estimates if x.startswith('blip')][0];e=r.estimates[k];ic=e.influence_curve
    print('weights',wt,k,e.inference,'centring set:',e.centring is not None,'reported var/row-share var',round(e.variance/influence_variance(ic,cl),5),'reported/weight-share var',round(e.variance/influence_variance(ic,cl,f.w.to_numpy()),5))
    if wt:
        s=_centring_shares(cl,None,J);q=_centring_shares(cl,f.w.to_numpy(),J)
        print('largest share rows',s.max().round(4),'weights',q.max().round(4))
        S=np.bincount(cl,ic);t=(S**2).sum()/n**2
        for nm,sh in(('row-share factor',s),('weight-share factor',q)):
            g=(1-sh)*np.sqrt(J/(J-1));print(nm,'reported var / sum S_g^2',round(influence_variance(ic*g[cl],cl,f.w.to_numpy())/t,4))
