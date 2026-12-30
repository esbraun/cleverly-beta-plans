"""Coverage of the SDR working-model difference on draws whose visit-2 node under a has no event.
No weights at all: argument 'plain'. With 20% of the rows at weight 0: 'zero'."""
import sys,os,warnings; sys.path.insert(0,os.environ["PROBES"])
import trial as t, numpy as np, pandas as pd
from cleverly.longitudinal import SDR,LTMLE
warnings.simplefilter("ignore")
LR,OLS=t.LogisticRegression,t.LinearRegression
mode,n,pa,h1,h2,want,folds=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5]),int(sys.argv[6]),int(sys.argv[7])
truth=(h1+(1-h1)*h2)-(.2+.8*.2)
seed=0;draws=0;out=[];lab=set();st={}
while len(out)<want and draws<200000:
    r=np.random.default_rng([382,seed]); seed+=1; draws+=1
    W=r.integers(0,2,n);A=(r.random(n)<pa).astype(int)
    wt=(r.random(n)>=.2).astype(float) if mode=="zero" else np.ones(n)
    y=r.random(n)<np.where(A,h1,.2); y2=y|(r.random(n)<np.where(A,h2,.2))
    m=(A==1)&~y; live=m&(wt>0)
    if y2[live].any() or not (y&(A==1)&(wt>0)).any() or (mode=="zero" and not y2[m].any()): continue
    d=pd.DataFrame(dict(W=W,A=A,wt=wt,Y1=y*1.,Y2=y2*1.))
    try:
        res=SDR({"a":1,"b":0},msm=t.model.MSM(design=t.design,terms=("intercept","a"),design_kind="known"),simultaneous=False,n_folds=folds,random_state=0,outcome_learner=LR(),treatment_learner=LR(),pseudo_learner=OLS(),horizons=[2]).fit(d,outcome=["Y1","Y2"],treatment="A",baseline=["W"],**({"weights":"wt"} if mode=="zero" else {}))
    except Exception as e:
        st[type(e).__name__]=st.get(type(e).__name__,0)+1; out.append(None); continue
    e=res.estimates["msm_regimen[a]"]; st[e.inference]=st.get(e.inference,0)+1; lab.add(e.support.label)
    if e.inference=="influence_curve":
        lo,hi=e.ci; out.append(lo<=truth<=hi)
    else: out.append(None)
s=[x for x in out if x is not None]
print(sys.argv[1:],"exposure %d/%d"%(len(out),draws),st,lab,"covers %d of %d"%(sum(s),len(s)),flush=True)
