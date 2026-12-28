import sys,warnings;warnings.filterwarnings("ignore");sys.path.insert(0,".")
import numpy as np,pandas as pd
from dataclasses import replace
from cleverly.inference import implied_correlation
from multiprocessing import Pool
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from cleverly.interventions import Incremental
def m(d,g): return d*g/(d*g+1-g)
CASES={"rare n20000 x2 known":(20000,.0091,.00091,2.,True,False,400),"rare n4000 x2 known":(4000,.045,.0045,2.,True,False,600),"n1000 x1.05 known":(1000,.4,.3,1.05,True,False,800),"n1000 x1.05 fitted cv":(1000,.4,.3,1.05,False,True,300),"rare n4000 x2 fitted":(4000,.045,.0045,2.,False,False,500)}
def one(a):
    c,i=a;n,p1,p0,od,known,cf,_=CASES[c]
    rng=np.random.default_rng([hash(c)%1000 if 0 else list(CASES).index(c),i]);W=rng.normal(size=n);g=np.full(n,.5) if known else expit(.4*W);A=rng.binomial(1,g)
    f=pd.DataFrame(dict(Y=rng.binomial(1,np.where(A==1,p1,p0)),A=A,W=W,g0=1-g,g1=g))
    kw=dict(treatment_probabilities={0:"g0",1:"g1"}) if known else {}
    r=TMLE(outcome_learner=LogisticRegression(C=1e6),treatment_learner=LogisticRegression(C=1e6),cross_fit=cf,n_folds=5,simultaneous=False,incremental=[Incremental(1.0),Incremental(od)],estimands=None,random_state=0).fit(f,outcome="Y",treatment="A",covariates=["W"],**kw).single()
    e=[v for k,v in r.estimates.items() if k.startswith("ate")][0]
    x=np.random.default_rng(0).normal(size=400000);G=np.full(1,.5) if known else expit(.4*x);tr=float(np.mean(m(od,G)-G)*(p1-p0))
    lo,hi=e.ci;s=e.std_error;pv=e.pvalue;sc=e.interval_scale
    q=e
    if implied_correlation(e._default_variance(),e.components[0].variance,e.components[1].variance)>.3: q=replace(e,components=None,skew_interval=True)
    l2,h2=q.ci;pv2=q.pvalue;sc2=q.interval_scale;df=q.effective_df
    return c,lo>tr,hi<tr,abs(e.psi-tr)>1.96*s,l2>tr,h2<tr,hi-lo,h2-l2,2*1.96*s,pv<.05,pv2<.05,abs(e.psi/s)>1.96,(l2>0 or h2<0)==(pv2<.05),sc+">"+sc2,df
if __name__=="__main__":
    J=[(c,i) for c,v in CASES.items() for i in range(v[-1])]
    with Pool(4) as P_: R=P_.map(one,J,chunksize=10)
    D=pd.DataFrame(R,columns="case m_lo m_hi wald_miss s_lo s_hi len_m len_s len_w rej_m rej_s rej_w invert scales df".split())
    for c,g in D.groupby("case",sort=False): print(c,len(g),"MOVER",round(1-g.m_lo.mean()-g.m_hi.mean(),3),"new",round(1-g.s_lo.mean()-g.s_hi.mean(),3),"wald",round(1-g.wald_miss.mean(),3),"len/wald mover %.2f new %.2f"%(g.len_m.mean()/g.len_w.mean(),g.len_s.mean()/g.len_w.mean()),"reject0 %.2f %.2f %.2f"%(g.rej_m.mean(),g.rej_s.mean(),g.rej_w.mean()),"inversion agrees",g.invert.mean(),set(g.scales),"df med %.0f"%g.df.median())
