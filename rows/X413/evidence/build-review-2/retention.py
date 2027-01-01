"""Retention depends on treatment. Counts must use the chance to stay under the plan for every person."""
import cross as C,numpy as np,pandas as pd,sys
from unittest.mock import patch
from simple import half,unit
R=C.R; LR=C.S.logistic; from cleverly.longitudinal import LTMLE; from cleverly.learners import GLM; from cleverly.estimators import TMLE
def cap(fn):
    b={}; o=R.overlap_cautions
    def rec(w,f,s,sh=None): b[w]=(f,s); return o(w,f,s,sh)
    with patch.object(R,"overlap_cautions",rec): return fn(),b
PA,SH,RT,EF=map(float,sys.argv[1:5]); r=np.random.default_rng(5); n=2000; S=r.binomial(1,SH,n); a=r.binomial(1,PA,n); ret=np.where(a==1,np.where(S,RT,.9),.95); c=r.binomial(1,ret); y=r.binomial(1,.2+EF*S*a,n); d=pd.DataFrame(dict(S=S*1.,SA=0.,A=a,C=c,Y=np.where(c==1,y,np.nan)))
class CellLR(C.S.LogisticRegression):  # saturated in the two binary columns
    def _x(s,X): X=np.asarray(X,float); return np.c_[X,X[:,:1]*X[:,1:2]] if X.shape[1]>1 else X
    def fit(s,X,y,sample_weight=None): return super().fit(s._x(X),y,sample_weight)
    def predict_proba(s,X): return super().predict_proba(s._x(X))
mk=lambda: CellLR(C=1e6)
dd=d.drop(columns="SA")
f,b=cap(lambda:LTMLE({"always":1,"never":0},reference="never",n_folds=1,outcome_learner=mk(),pseudo_learner=GLM(),treatment_learner=LR(),censoring_learner=mk(),simultaneous=False,random_state=1,g_bounds=(1e-4,1.)).fit(dd,outcome="Y",baseline=["S"],treatment=["A"],censoring=["C"],time_varying=[[]]))
F=next(x for x in f.fits.values() if x.regimen.label=="always"); e=f.estimates["ey_regimen[always]"]; g=np.asarray(F.cumulative_unbounded)[:,0]; lim=np.asarray(F.cumulative)[:,0]
print("LTMLE builder",b["ey_regimen[always], visit 1"],"| plan chance",half(1/lim,g),unit(1/lim,g,np.ones(n),1.,np.sqrt((np.asarray(e.influence_curve)**2).sum())), "true expected",half(1/np.where(S,RT*PA,.9*PA),np.where(S,RT*PA,.9*PA)),[k.code for k in e.cautions])
f,b=cap(lambda:TMLE(cross_fit=False,estimands=("ey1","ey0","ate"),outcome_learner=mk(),treatment_learner=LR(),missingness_learner=mk(),g_bounds=(1e-4,.9999),nuisance_bound=1e-4,random_state=1).fit(dd,delta="C",outcome="Y",covariates=["S"],treatment="A").single())
N=f.nuisance; G=np.asarray(N.propensity.values)[:,1]; print("missingness shape",np.shape(N.missingness)); print("TMLE builder",b, f["ey1"].cautions)
