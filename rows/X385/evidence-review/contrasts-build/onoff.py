"""The level rule on against off, over 17 kinds of fit. Every returned difference must equal the off fit.\nusage: onoff.py SEEDS [KIND ...], with the library on PYTHONPATH."""
import warnings; warnings.simplefilter('ignore')
import numpy as np, pandas as pd, importlib, collections, sys
import cleverly.longitudinal.estimator as E
from cleverly.longitudinal import LTMLE,DynamicRegimen,SDR,IPSI
from cleverly.estimators import TMLE,DRTMLE,CTMLE,AdaptiveIPTW
from cleverly.interventions import Rule,Static,Stochastic
from sklearn.linear_model import LogisticRegression as Lo, LinearRegression as Li
T=importlib.import_module("cleverly.estimators.tmle")
real=E._level_details; arms=T._arms_read_by_code
def noarms(*a,**k):
    v=arms(*a,**k); h=k.get('hits')
    if h is not None: h.clear()
    return v
def frame(seed,n=800,p=.08,miss=0,vis=1,ev=False):
    g=np.random.default_rng(seed); V=g.integers(0,2,n); W=g.normal(size=n); A=g.binomial(1,.35+.2*V); 
    B=g.binomial(1,.4+.1*A); pr=np.where((V==1)&(A==1),.012,p+.1*(V==0)+.05*(W>0))
    d=pd.DataFrame(dict(V=V,W=W,A=A,B=B,Y=g.binomial(1,pr).astype(float),w=g.uniform(.5,2,n),Y1=g.binomial(1,.05,n).astype(float)))
    if miss:
        d['D']=g.binomial(1,.85,n); d.loc[d.D==0,'Y']=np.nan
    return d
rule=lambda h:np.asarray(h['V'])*1.
def pt(cls=TMLE,cf=False,wt=False,miss=0,sto=False,**kw):
    def go(d):
        iv=[Rule(rule,'r',rule_kind='known'),Static(0),Static(1)]
        if sto: iv.append(Stochastic(lambda h:np.c_[1-.7*np.asarray(h['V']),.7*np.asarray(h['V'])],'s',density_kind='known'))
        opts=dict(interventions=iv) 
        e=cls(outcome_learner=Lo(),treatment_learner=Lo(),cross_fit=cf,random_state=0,simultaneous=False,estimands=None,**opts,**kw)
        a=dict(outcome='Y',treatment='A',covariates=['V','W'])
        if wt:a['weights']='w'
        if miss:a['delta']='D'
        r=e.fit(d,**a); return r.single() if hasattr(r,'single') else r
    return go,dict(miss=miss)
def lt(cls=LTMLE,two=False,wt=False,miss=0,folds=1,ev=False,sto=False,**kw):
    def go(d):
        if two: pl={'r':DynamicRegimen('r',(1,rule),rule_kind='known'),'n':(1,0),'a':(1,1),'z':(0,0)}
        else: pl={'r':DynamicRegimen('r',(rule,),rule_kind='known'),'n':0,'a':1}
        if sto: pl['s']=DynamicRegimen('s',((1,) if two else ())+(Stochastic(lambda h:np.c_[1-.7*np.asarray(h['V']),.7*np.asarray(h['V'])],'s',density_kind='known'),),rule_kind='known')
        o=dict(n_folds=folds,random_state=0,outcome_learner=Lo(),treatment_learner=Lo(),simultaneous=False,reference='n'); o.update(kw)
        if cls is not SDR and two or ev: o.setdefault('pseudo_learner',Li())
        if o.get('survival_model')=='hazard': o.pop('pseudo_learner',None)
        d=d.copy(); a=dict(outcome='Y',treatment=['B','A'] if two else ['A'],baseline=['V','W'],time_varying=[[]]*(1+two))
        if miss: d['C']=d.D; a['censoring']=['C'] if not two else None; o['censoring_learner']=Lo()
        if wt:a['weights']='w'
        if ev:
            d.loc[d.Y1==1,'Y']=np.nan; d.loc[d.Y1==1,'A']=np.nan; a['outcome']=['Y1','Y']
        return cls(pl,**o).fit(d,**a)
    return go,dict(miss=miss)
C={'pt':pt(),'pt_cf':pt(cf=True),'pt_w':pt(wt=True),'pt_miss':pt(miss=1),'pt_sto':pt(sto=True),'pt_repeats':pt(cf=True,repeats=3),'dr':pt(DRTMLE),
 'lt':lt(),'lt_cf':lt(folds=5),'lt_w':lt(wt=True),'lt_miss':lt(miss=1),'lt_sto':lt(sto=True),'lt2':lt(two=True),'lt2_sto':lt(two=True,sto=True),'lt2_cf':lt(two=True,folds=5),'sdr':lt(SDR),'ev':lt(two=True,ev=True),'evh':lt(two=True,ev=True,survival_model='hazard')}
def flat(e):
    d=e.to_dict(); return {k:v for k,v in d.items() if 'reason' not in k and k not in('support',)}
def same(a,b):
    if set(a)!=set(b): return sorted(set(a)^set(b))
    return [k for k in a if not (a[k]==b[k] or (isinstance(a[k],float) and isinstance(b[k],float) and np.isnan(a[k]) and np.isnan(b[k])))]
R=int(sys.argv[1])
for name in (sys.argv[2:] or C):
    go,k=C[name]; cnt=collections.Counter(); bad=[]
    for s in range(R):
        d=frame(s,**k)
        if not ((d.Y.fillna(0)*d.V*d.A).sum()==0): continue
        E._level_details=real;T._arms_read_by_code=arms
        try: on=go(d)
        except Exception as x: cnt[type(x).__name__+str(x)[:150]]+=1; break
        E._level_details=lambda *a,**kw:(); T._arms_read_by_code=noarms; off=go(d)
        for q,e in on.estimates.items():
            o=off.estimates[q]; kind='diff' if e.components else e.scale
            if e._restored:
                cnt['restored '+('paid' if e._added else 'zero')]+=1; z=same(flat(e),flat(o))
                if z or e.support.label!=o.support.label: bad.append((s,q,z,e.support.label,o.support.label))
            elif e.inference!=o.inference: cnt[f'held {kind} {o.interval_scale if o.supplies_inference else o.inference}'+(' gap' if o._hidden>o._added else '')]+=1
            elif same(flat(e),flat(o)): bad.append((s,q,'unhit differs',same(flat(e),flat(o))))
    print(name,dict(cnt),'BAD',bad[:3],len(bad),flush=True)
