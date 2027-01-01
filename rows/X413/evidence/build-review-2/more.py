import cross as C,numpy as np,pandas as pd
from unittest.mock import patch
from simple import half,unit
R=C.R; S=C.S; from cleverly.estimators import TMLE; import cleverly.estimators as Es; from cleverly.longitudinal import LTMLE; from cleverly.learners import GLM
def cap(fn):
    b={}; l={}; o=R.overlap_cautions; q=R.limit_caution
    def rec(w,f,s,sh=None): b[w]=(round(float(f),3),round(float(s),3)) if f is not None and s is not None else (f,s); return o(w,f,s,sh)
    def li(w,v): l[w]=v; return q(w,v)
    with patch.object(R,"overlap_cautions",rec),patch.object(R,"limit_caution",li): r=fn()
    return r,b,l
def g1(seed=1,n=6000,known=False):
    r=np.random.default_rng(seed); x=r.binomial(1,.04,n); a=r.binomial(1,np.where(x,.01,.5)); return pd.DataFrame(dict(X=x*1.,A=a,Y=r.binomial(1,.1+.55*x*a)))
d=g1()
kw=dict(outcome="Y",covariates=["X"],treatment="A"); opt=dict(outcome_learner=S.logistic(),treatment_learner=S.logistic(),random_state=1,g_bounds=(.05,.95))
def show(t,f,b,l,names=("ey1","ate","att","atc")):
    print(t,b,l); 
    for k in f.estimates: print("   ",k,[(c.code,round(c.count,2) if c.count is not None else None,c.where) for c in f.estimates[k].cautions],[a for a in f.estimates[k].assumptions if "checked" in a])
if __name__=="__main__":
    f,b,l=cap(lambda:TMLE(cross_fit=False,estimands=("ey1","ey0","ate","rr"),**opt).fit(d,**kw).single()); g=np.asarray(f.nuisance.propensity.values)[:,1]; s=np.sqrt((np.asarray(f["ey1"].influence_curve)**2).sum()); print("script",half(1/np.maximum(g,.05),g),unit(1/np.maximum(g,.05),g,np.ones(len(g)),1.,s)); show("TMLE",f,b,l)
    for form in("one_step",None):
        try:
            f,b,l=cap(lambda:Es.AdaptiveIPTW(cross_fit=False,estimands=("ey1","ey0","ate"),**({"form":form} if form else {}),**opt).fit(d,**kw).single()); show("AIPTW "+str(form),f,b,l)
        except Exception as e: print("AIPTW",form,repr(e)[:300])
    for nm,est in(("ATT",("att",)),("ATC",("atc",))):
        f,b,l=cap(lambda:TMLE(cross_fit=False,estimands=est,**opt).fit(d,**kw).single()); show(nm,f,b,l)
    for nm in("CTMLE","DRTMLE"):
        try:
            f,b,l=cap(lambda:getattr(Es,nm)(cross_fit=False,estimands=("ey1","ey0","ate"),**opt).fit(d,**kw).single()); show(nm,f,b,l)
        except Exception as e: print(nm,repr(e)[:300])
    f,b,l=cap(lambda:LTMLE({"always":1,"never":0},reference="never",n_folds=2,outcome_learner=S.logistic(),pseudo_learner=GLM(),treatment_learner=S.logistic(),simultaneous=False,random_state=1).fit(d,outcome="Y",baseline=["X"],treatment=["A"],time_varying=[[]])); show("LTMLE 2 folds",f,b,l)
