"""Weighted fit, unequal clusters: do variance, covariance() and band terms agree under a row-share factor too?"""
import numpy as np,pandas as pd,warnings
from dataclasses import replace
from cleverly.longitudinal import StructuralNestedMean
from cleverly.learners import GLM
from cleverly.inference.cluster import _centring_shares
from cleverly.inference.multiplier import band_scores,_band_centring
import cleverly.longitudinal.structural as S
warnings.simplefilter('ignore')
rng=np.random.default_rng(1);J=45;sz=np.r_[np.full(40,20),np.full(5,80)];cl=np.repeat(np.arange(J),sz);n=len(cl)
W=rng.normal(size=n);A1=rng.binomial(1,.5,n);L2=W+A1+rng.normal(size=n);A2=rng.binomial(1,.5,n)
f=pd.DataFrame(dict(W=W,A1=A1,L2=L2,A2=A2,Y=L2+A1+A2+rng.normal(size=J)[cl]+rng.normal(size=n),id=cl,w=np.exp(.8*rng.normal(size=J))[cl]))
o=S._solve
for nm,mass in (('row-share factor',None),('weight-share factor',f.w.to_numpy())):
    s=_centring_shares(cl,mass,J);g=((1-s)*np.sqrt(J/(J-1)))[cl]
    S._solve=lambda st,w: (lambda r: replace(r,psi_curve=r.psi_curve*g[:,None]))(o(st,w))
    r=StructuralNestedMean({"a":1,"n":0},reference="n",outcome_learner=GLM(family="gaussian"),treatment_learner=GLM(family="binomial"),n_folds=5,random_state=1).fit(f,outcome="Y",treatment=["A1","A2"],baseline=["W"],time_varying=[[],["L2"]],family="gaussian",id="id",weights="w")
    ks=[x for x in r.estimates if x.startswith('blip')];e=r.estimates[ks[0]];cov=np.asarray(r.covariance(ks))
    it=[(k,r.estimates[k]) for k in ks];ic=np.column_stack([x.influence_curve for _,x in it])
    b=band_scores(ic,cl,_band_centring(it));b=np.asarray(b[0] if isinstance(b,tuple) else b)
    plain=(np.bincount(cl,e.influence_curve/n)**2).sum()
    T=(np.bincount(cl,e.influence_curve/g)**2).sum()/n**2
    print(nm,'covariance diag/variance',cov[0,0]/e.variance,'band sum sq/variance (up to a constant)',(b[:,0]**2).sum()/e.variance/n**2,'variance/plain sum',round(e.variance/T,4))
