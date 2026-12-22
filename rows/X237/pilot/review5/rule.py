"""Fits where a pair answers the governing ratio while another ratio is past its limit, with main's label."""
import warnings; warnings.simplefilter("ignore")
import sys,collections; sys.path.insert(0,"/home/user/cleverly-tmle")
import numpy as np,pandas as pd
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures,SplineTransformer
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from cleverly.learners import GLM
from cleverly.inference.cluster import _arms_vary_by_cluster as gate
def fit(J,m,whole,p,Q,i):
    g=np.random.default_rng([J,m,i]); ids=np.repeat(np.arange(J),m); n=J*m; x=g.normal(size=(n,p))
    A=(g.permutation(J)%2)[ids] if whole else g.binomial(1,.5,n); Y=(g.random(n)<g.uniform(.15,.65,J)[ids]+.1*A).astype(int)
    f=pd.DataFrame(x,columns=[f"W{j}" for j in range(p)]); cov=list(f); f["A"]=A; f["Y"]=Y; f["g"]=ids
    e=TMLE(outcome_learner=Q,treatment_learner=GLM(),estimands=("ate",),reference=0,random_state=i,simultaneous=False,cross_fit=False,n_jobs=1).fit(f,outcome="Y",treatment="A",covariates=cov,id="g").single()["ate"]
    return e.support.row,e.support.label,"fires" if gate([A==0,A==1],ids,np.full(J,float(m))) else "silent"
Qx=make_pipeline(PolynomialFeatures(2,interaction_only=True),LogisticRegression(C=1e6,max_iter=2000))
for J in (40,60,80): print(f"products of A and one covariate, {J} clusters of 20 treated whole: pooled 3/{J}={3/J:.3f}, arm 1/{J//2}={2/J:.3f}",dict(collections.Counter(fit(J,20,True,1,Qx,i) for i in range(20))))
for J,m in ((10,10),(10,12),(10,14),(10,30),(10,40),(12,12)): print(f"additive, 2 covariates, {J} clusters of {m} by row: rows {3/(J*m):.4f} ({3/(J*m)/.02:.2f}x), cap {3/J:.2f} ({3/J/.2:.2f}x)",dict(collections.Counter(fit(J,m,False,2,GLM(),i) for i in range(20))))
g=np.random.default_rng(1); r=lambda D: np.linalg.matrix_rank(np.column_stack([np.ones(len(D)),D]))-1
for nm,X in (("continuous",g.normal(size=(500,3))),("one binary input",np.column_stack([g.normal(size=(500,2)),g.binomial(1,.5,500)]))):
    for kw in ({},{"include_bias":False}):
        t=SplineTransformer(**kw).fit(X); D=t.transform(X); print("spline",nm,kw,"bases",D.shape[1],"rank beside the intercept",r(D),"plan's count",D.shape[1]-(3 if t.include_bias else 0))
for kw in ({},{"include_bias":False}):
    t=PolynomialFeatures(2,**kw).fit(np.zeros((3,8))); print("poly on 8 inputs",kw,t.n_output_features_)
from scipy import stats
ok=lambda n,q,d:1-stats.binom.cdf(int(np.ceil(d/.02))-1,n,q)
print("cell 12: 22 and 23 columns stay inside",ok(2000,.6,22),ok(2000,.6,23),"cell 14: 7 and 8",ok(4000,.1,7),ok(4000,.1,8))
for d in (18,19): print("cell 13:",d,stats.binom.cdf(2000-int(np.ceil(d/.02)),2000,.5)-stats.binom.cdf(int(np.ceil(d/.02))-1,2000,.5))
