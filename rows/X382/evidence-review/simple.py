"""The smaller repair: every constant_target call reads positive-weight rows, except msm.py:718.
No scope flag. (1) working models against today, bit for bit; (2) every other route against deletion;
(3) positive weights against today, bit for bit."""
import sys,os,warnings; sys.path.insert(0,os.environ["PROBES"])
import trial as t, numpy as np, pandas as pd, inspect, importlib
from collections import Counter
from cleverly.longitudinal import IPSI,SequentialGComputation,SequentialIPW,SDR,LTMLE
from cleverly.interventions import Incremental
from cleverly.longitudinal import sequential as seq
warnings.simplefilter("ignore")
mods=[importlib.import_module("cleverly.longitudinal."+m) for m in("sequential","sdr","ipsi","baselines","joint")]+[importlib.import_module("cleverly.riesz.longitudinal"),importlib.import_module("cleverly.validation.longitudinal")]
names=["_fluctuate_node","_fluctuate_node_ruled","_fluctuate_node_bounded"]
old=[getattr(seq,k) for k in names]
new=[]
for fn in old:
    src=inspect.getsource(fn).replace("[fitted_on] == constant","[fitted_on & (current > 0)] == constant")
    ns={}; exec("from __future__ import annotations\n"+src,vars(seq),ns); new.append(ns[fn.__name__])
def switch(on,w):
    t.current=seq.current=np.asarray(w,float)
    for m in mods: m.constant_target=t.masked if on else t.original
    for k,o,n in zip(names,old,new): setattr(seq,k,n if on else o)
LR,OLS=t.LogisticRegression,t.LinearRegression
seeds=[7,11,18,26,47,67,73,80,95,102,115,138,144,188]
kw=dict(outcome=["Y1","Y2"],treatment="A",baseline=["W"],weights="wt")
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
ks=[i for i in range(200) if exposed(tv(i))]
ab={"a":1,"b":0}; L=dict(outcome_learner=LR(),treatment_learner=LR(),pseudo_learner=OLS(),random_state=0,horizons=[2])
msm=lambda:t.model.MSM(design=t.design,terms=("intercept","a"),design_kind="known")
def res(f,d,k):
    r=f().fit(d,**k)
    return [(n,e.psi,e.inference,e.plugin_std_error,e.support.label) for n,e in r.estimates.items()], np.concatenate([np.asarray(e.influence_curve) for e in r.estimates.values()])
M={"%s msm folds=%d"%(c.__name__,f):(lambda c=c,f=f:c(ab,msm=msm(),simultaneous=False,n_folds=f,**L)) for c in(LTMLE,SDR) for f in(1,5)}
def run(on,f,d,k):
    switch(on,d.wt)
    try: return res(f,d,k)
    except Exception as e: return (type(e).__name__,str(e)[:80]),np.zeros(0)
for nm,f in M.items():
    same=0;dmax=0;st=0
    for i in seeds:
        d=t.sample(i); a,b=run(False,f,d,kw),run(True,f,d,kw)
        same+=a[0]==b[0] and np.array_equal(a[1],b[1]); 
        if len(a[1]) and len(b[1]): dmax=max(dmax,max(abs(x[1]-y[1]) for x,y in zip(a[0],b[0]))); st+=[x[2] for x in a[0]]==[x[2] for x in b[0]]
    print("(1)",nm,"bit-identical",same,"same status",st,"of",len(seeds),"max shift",dmax,flush=True)
d2=tv
P={"LTMLE":lambda:LTMLE(ab,reference="b",simultaneous=False,n_folds=1,**L),"SDR":lambda:SDR(ab,reference="b",simultaneous=False,n_folds=1,**L),
 "IPW Hajek":lambda:SequentialIPW(ab,reference="b"),"IPW HT":lambda:SequentialIPW(ab,reference="b",normalization="horvitz_thompson"),"G-comp":lambda:SequentialGComputation(ab,reference="b"),
 "IPSI":lambda:IPSI({"a":1,"b":Incremental(1.)},reference="b",n_folds=1,**L)}
for nm,f in P.items():
    for lab,keys,samp,k in(("one treatment",seeds,t.sample,kw),("two treatments",ks,tv,two)):
        if nm=="IPSI" and lab[0]=="o": continue
        eq=pos=0; shift=0; tot=len(keys); lost=0
        for i in keys:
            d=samp(i); x=d[d.wt>0].reset_index(drop=True)
            b=run(True,f,d,k); o=run(False,f,x,k); base=run(False,f,d,k)
            s=lambda r:[(v[0],v[2],v[4]) for v in r[0]]
            eq+=s(b)==s(o); shift=max(shift,max(abs(u[1]-v[1]) for u,v in zip(b[0],base[0]))); lost+=s(base)!=s(o)
            p=d.assign(wt=1.+d.W); u,v=run(False,f,p,k),run(True,f,p,k); pos+=u[0]==v[0] and np.array_equal(u[1],v[1])
        print("(2)",nm,lab,"| differs from deletion today",lost,"| agrees with the rule",eq,"of",tot,"| max point shift %.1e"%shift,"| (3) positive weights bit-identical",pos,flush=True)
