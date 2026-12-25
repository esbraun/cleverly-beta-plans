"""Working model with a continuous modifier on an uncentred scale. No event in arm 0 before a date."""
from common import *
from cleverly.estimators import TMLE
from cleverly.msm import MSM
from sklearn.linear_model import LogisticRegression
rng=np.random.default_rng(0); n=2000
for name,shift,scale in (("centred",0,1),("year",2000,1),("unix s, one year",1.7e9,3e7),("unix s, one day",1.7e9,8.6e4),("unix s, one hour",1.7e9,3.6e3),("unix ns, one second",1.7e18,1e9)):
    for sep in (False,True):
        v=np.round(rng.uniform(0,1,n)*(1 if not sep else 1),3); 
        a=rng.binomial(1,.5,n)
        # separated: a threshold in v decides the outcome
        y=(v>.5).astype(int) if sep else rng.binomial(1,.2+.5*v)
        d=pd.DataFrame(dict(y=y,a=a,v=shift+scale*v))
        m=MSM(design=lambda t,x: np.column_stack([np.ones(len(x)),np.full(len(x),float(t)) if np.isscalar(t) else t, np.asarray(x["v"],float)]),terms=("c","a","v"),design_kind="known")
        ql=KnownClass(lambda x: np.clip(.2+.5*(x[:,-1]-shift)/scale,.05,.95))
        try:
            r=TMLE(outcome_learner=ql,treatment_learner=half(),n_folds=2,random_state=0,msm=m,estimands=["msm"]).fit(d,outcome="y",treatment="a",covariates=["v"]).single()
        except Exception as e: print(name,sep,type(e).__name__,str(e)[:200]); continue
        print("##",name,"separated" if sep else "root exists"); show("",r); info(r)
