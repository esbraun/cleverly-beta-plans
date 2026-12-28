"""Pilot of the study's cells through the package. new rule = replace(components=None, skew_interval=True) when r>.3."""
import sys,warnings;warnings.filterwarnings("ignore");sys.path.insert(0,".")
import numpy as np,pandas as pd
from dataclasses import replace
from cleverly.inference import implied_correlation
from multiprocessing import Pool
from scipy.special import expit
from sklearn.linear_model import LogisticRegression,LinearRegression
from cleverly.estimators import TMLE
from cleverly.interventions import Incremental
from cleverly.longitudinal import LTMLE,DynamicRegimen
def rule(h): return (np.asarray(h['L2'])>-.4).astype(float)
LR=lambda:LogisticRegression(C=1e6,max_iter=500)
def ate_law(n,rng):   # one strong binary covariate, rare in the rest: r about .6
    w=rng.binomial(1,.2,n);a=rng.binomial(1,.3+.2*w);q=np.where(w==1,.80-.35*a,.01);return pd.DataFrame(dict(Y=rng.binomial(1,q),A=a,W=w))
ATE_TRUTH=.2*-.35
def lt_law(n,rng):
    w=rng.normal(size=n);a1=rng.binomial(1,expit(.3*w));l=.4*w-.4*a1+rng.normal(size=n);a2=rng.binomial(1,expit(.3*l+.3*a1))
    y=rng.binomial(1,expit(-4.4+.5*w+.8*l+1.6*a2+.3*a1));return pd.DataFrame(dict(W=w,A1=a1,L2=l,A2=a2,Y=y))
def lt_truth():
    rng=np.random.default_rng(5);n=8_000_000;w=rng.normal(size=n);l=.4*w-.4+rng.normal(size=n);f=lambda a2:expit(-4.4+.5*w+.8*l+1.6*a2+.3).mean()
    return f(1)-f((l>-.4).astype(float))
def one(a):
    c,i,tr=a;rng=np.random.default_rng([8,["ate","lt"].index(c),i])
    if c=="ate":
        # saturated through an A*W column would need a learner; use strata-exact logistic with interaction
        from sklearn.pipeline import make_pipeline;from sklearn.preprocessing import PolynomialFeatures
        e=TMLE(outcome_learner=make_pipeline(PolynomialFeatures(2,interaction_only=True),LR()),treatment_learner=LR(),cross_fit=False,simultaneous=False,random_state=0).fit(ate_law(2000,rng),outcome="Y",treatment="A",covariates=["W"]).single()["ate"]
    else:
        def always(h): return np.ones(len(h))
        r=LTMLE({"always":(1,1),"adapt":DynamicRegimen("adapt",(1,rule),rule_kind="known")},reference="adapt",n_folds=1,simultaneous=False,random_state=0,outcome_learner=LR(),pseudo_learner=LinearRegression(),treatment_learner=LR()).fit(lt_law(3000,rng),outcome="Y",treatment=("A1","A2"),baseline=("W",),time_varying=((),("L2",)))
        e=[v for k,v in r.estimates.items() if k.startswith("ate")][0]
    if e.components is None: return None
    rr=implied_correlation(e._default_variance(),e.components[0].variance,e.components[1].variance)
    q=replace(e,components=None,skew_interval=True) if rr>.3 else e
    s=e.std_error;l,h=e.ci;l2,h2=q.ci
    return c,rr,l>tr,h<tr,l2>tr,h2<tr,e.psi-1.96*s>tr,e.psi+1.96*s<tr,(h-l)/s/3.92,(h2-l2)/s/3.92,e.psi,s
if __name__=="__main__":
    t={"ate":ATE_TRUTH,"lt":lt_truth()};print(t);N=dict(ate=int(sys.argv[1]),lt=int(sys.argv[2]))
    import inspect;
    try: print(one(("lt",0,t["lt"])));print(one(("ate",0,t["ate"])))
    except Exception as ex: import traceback;traceback.print_exc();print(inspect.signature(LTMLE));sys.exit()
    with Pool(4) as P: R=[x for x in P.imap_unordered(one,[(c,i,t[c]) for c in N for i in range(N[c])],chunksize=10) if x]
    D=pd.DataFrame(R,columns="c r ml mh sl sh wl wh lm ls psi se".split())
    for c,g in D.groupby("c"): print(c,len(g),"r",g.r.median().round(3),g.r.min().round(2),g.r.max().round(2),"MOVER lo/hi",g.ml.mean().round(4),g.mh.mean().round(4),"new",g.sl.mean().round(4),g.sh.mean().round(4),"wald",g.wl.mean().round(4),g.wh.mean().round(4),"len",g.lm.mean().round(3),g.ls.mean().round(3),"bias/sd",((g.psi.mean()-t[c])/g.psi.std()).round(3),"se/sd",(g.se.mean()/g.psi.std()).round(3))
