"""Price for event curves under a rule that treats by a time-varying state. Shipped hazard LTMLE.
A mean is newly withheld when, among followers at risk at the horizon, a level received at a visit <= horizon has no
variation while the whole set has. R is the largest standard error (rule-of-three risk, capped at .5) over today's."""
import sys,warnings; warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from cleverly.longitudinal import LTMLE,DynamicRegimen
from sklearn.linear_model import LogisticRegression, LinearRegression
haz,n,seed0,N,kind=float(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
T=6
def draw(g,n,do=None):
    alive=np.ones(n,bool); d={}; fol=np.ones(n,bool); W=np.ones(n)
    prev=np.zeros(n)
    for t in range(1,T+1):
        L=(g.random(n)<.25+.35*prev)*1.; p=np.where(L==1,.85,.15)
        A=(g.random(n)<p)*1. if do is None else (L if do=="rule" else np.zeros(n))
        u=g.random(n); r=haz*(1+1.5*L-.8*A)
        ev=alive&(u<r)
        d[f"L{t}"]=np.where(alive,L,np.nan); d[f"A{t}"]=np.where(alive,A,np.nan)
        d[f"Y{t}"]=np.where(alive,ev*1.,np.nan)
        alive=alive&~ev; prev=L
    return d
def cum(do):
    g=np.random.default_rng(1); d=draw(g,2_000_000,do); return np.cumsum([np.nansum(d[f"Y{t}"]) for t in range(1,T+1)])/2e6
tr,tn=cum("rule"),cum("never")
rows=[]
rule=DynamicRegimen("rule",tuple((lambda h,t=t:np.asarray(h[f"L{t}"])) for t in range(1,T+1)),rule_kind="known")
for s in range(seed0,seed0+N):
    g=np.random.default_rng(7700000+s); d=draw(g,n); df=pd.DataFrame(d); df["B"]=g.uniform(-1,1,n)
    Y=[f"Y{t}" for t in range(1,T+1)]
    try:
        r=LTMLE({"rule":rule,"never":(0,)*T},reference="never",survival_model="hazard",targeting="one_step",n_folds=1,random_state=0,pseudo_learner=LinearRegression(),
          outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression()).fit(df,outcome=Y,treatment=[f"A{t}" for t in range(1,T+1)],baseline=["B"],time_varying=[[f"L{t}"] for t in range(1,T+1)])
    except Exception as e:
        if s==seed0: raise
        continue
    if s==seed0: print([k for k in r.estimates][:20],file=sys.stderr)
    fol=np.ones(n,bool); w=np.ones(n)
    for h in range(1,T+1):
        L,A=d[f"L{h}"],d[f"A{h}"]; fol&=(A==L); w=np.where(fol,w/.85,0)
        y=d[f"Y{h}"]; live=fol&np.isfinite(y); allflat=np.ptp(y[live])==0
        hid=0.; flat=False
        for t in range(1,h+1):
            for b in (0,1):
                q=live&(d[f"A{t}"]==b); m=q.sum()
                if m and np.ptp(y[q])==0:
                    flat=True; p=min(.5,1-.025**(1/m)); hid=max(hid,(w[q]**2).sum()/n**2*p*(1-p))
        for nm,truth in ((f"rule",tr),("c",tn)):
            key=[k for k in r.estimates if (k.startswith("risk_regimen[rule") or k.startswith("ey_regimen[rule") if nm=="rule" else k.startswith(("rd_regimen[rule","ate_regimen[rule"))) and k.endswith(f"@ t={h}]")]
            if not key: continue
            e=r.estimates[key[0]]; tt=tr[h-1]-(0 if nm=="rule" else tn[h-1])
            sh=e.supplies_inference; hit=sh and e.ci[0]<=tt<=e.ci[1]
            se=e.std_error if sh else np.nan
            rows.append((nm,h,flat and not allflat,allflat,sh,hit,np.sqrt(1+hid/se**2) if sh and flat else np.nan))
    if (s-seed0)%5==4 or s==seed0+N-1: pd.DataFrame(rows,columns="est h flag allflat shown hit R".split()).assign(draws=s-seed0+1).to_csv(f"./ev_{haz}_{n}_{seed0}.csv",index=False)
