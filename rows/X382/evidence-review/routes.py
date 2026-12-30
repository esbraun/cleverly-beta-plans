"""Default (parametric) baselines and IPSI on a survival panel: base against deletion."""
import sys,warnings,os; sys.path.insert(0,os.environ["PROBES"])
import trial as t, numpy as np, pandas as pd
from collections import Counter
from cleverly.longitudinal import IPSI,SequentialGComputation,SequentialIPW,ParametricGFormula,SDR,LTMLE
from cleverly.interventions import Incremental
warnings.simplefilter("ignore")
LR,OLS=t.LogisticRegression,t.LinearRegression
seeds=[7,11,18,26,47,67,73,80,95,102,115,138,144,188]
surv=dict(outcome=["Y1","Y2"],treatment="A",baseline=["W"],weights="wt")
two=dict(outcome=["Y1","Y2"],treatment=["A1","A2"],baseline=["W"],time_varying=[["L1"],["L2"]],weights="wt")
def tv(seed):
    r=np.random.default_rng(seed); n=1000
    W,A1,L1,L2,A2=r.integers(0,2,(5,n)); wt=(r.random(n)>=.2).astype(float)
    y=r.random(n)<.2; A2=np.where(r.random(n)<.7,A1,1-A1)
    y2=y|(r.random(n)<np.where((A1==1)&(A2==1),.01,.2))
    d=pd.DataFrame(dict(W=W,L1=L1,A1=A1,Y1=y*1.,L2=L2.astype(float),A2=A2.astype(float),Y2=y2*1.,wt=wt))
    d.loc[d.Y1==1,['L2','A2']]=np.nan
    return d
def exposed(d):
    m=(d.A1==1)&(d.A2==1)&(d.Y1==0); return d.Y2[m].nunique()==2 and d.Y2[m&(d.wt>0)].nunique()==1
ks=[i for i in range(200) if exposed(tv(i))]; print("two-visit exposed of 200:",len(ks))
ab={"a":1,"b":0}
def ipsi(): return IPSI({"a":1,"b":Incremental(1.)},reference="b",horizons=[2],n_folds=1,random_state=0,outcome_learner=LR(),treatment_learner=LR(),pseudo_learner=OLS())
def sdr(): return SDR(ab,reference="b",horizons=[2],n_folds=1,random_state=0,outcome_learner=LR(),treatment_learner=LR(),pseudo_learner=OLS())
J=[("point treatment",seeds,t.sample,surv,{"IPW default":lambda:SequentialIPW(ab,reference="b"),
   "IPW HT default":lambda:SequentialIPW(ab,reference="b",normalization="horvitz_thompson"),
   "G-comp default":lambda:SequentialGComputation(ab,reference="b"),"parametric g-formula":lambda:ParametricGFormula(ab,reference="b")}),
   ("two treatments",ks[:14],tv,two,{"SDR":sdr,"IPW default":lambda:SequentialIPW(ab,reference="b"),"G-comp default":lambda:SequentialGComputation(ab,reference="b"),"IPSI static+tilt":ipsi})]
for panel,keys,samp,kw,R in J:
    for name,f in R.items():
        for ph in("all rows","deleted"):
            c=Counter(); msg=""
            for i in keys:
                d=samp(i)
                if ph=="deleted": d=d[d.wt>0].reset_index(drop=True)
                try:
                    r=f().fit(d,**kw); es={k:e for k,e in r.estimates.items() if "t=1]" not in k}
                    c[tuple(e.inference for e in es.values())]+=1
                    if i==keys[0]: msg=[(k,round(e.psi,5),e.plugin_std_error and round(e.plugin_std_error,5),e.support.label) for k,e in es.items()]
                except Exception as e: c[type(e).__name__]+=1; msg=str(e)[:250]
            print(panel,"|",name,"|",ph,"|",dict(c),"|",msg,flush=True)
