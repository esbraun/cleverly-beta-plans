"""Public intervals under random treatment in laws with unequal groups. Use: screen.py DRAWS. Fresh seeds from 615200000."""
import sys,warnings,collections; warnings.filterwarnings("ignore")
from multiprocessing import Pool
import numpy as np, pandas as pd
from cleverly.longitudinal import LTMLE, DynamicRegimen
from sklearn.dummy import DummyClassifier, DummyRegressor
X=["11","10","01","00","10"]; Z=["00","00","10","10","10"]
# people in strata S, D, T, U, C. The first three hold the published groups of 4 and 27 people.
SIZES={"4v27":(1,3,26,2,1),"27v4":(1,26,3,2,1),"5v27":(1,4,26,2,1),"8v8":(2,6,6,4,1),"4v27 big":(5,15,130,10,5),"27v4 big":(5,130,15,10,5)}
def plan(name,paths):
    t=np.array([list(p) for p in paths],int)
    return DynamicRegimen(name,(lambda q:t[q["S"].astype(int),0],lambda q:t[q["S"].astype(int),1]),rule_kind="known")
def one(a):
    law,flat,j=a; k=np.array(SIZES[law]); s=np.repeat(np.arange(5),k); n=len(s)
    mean=(k[0]+k[2])/4                      # expected followers of X at the last level
    r=1-flat**(1/mean)
    rng=np.random.default_rng([615200000,list(SIZES).index(law),int(1000*flat),j])
    A,B=rng.integers(0,2,(2,n)); x=np.array([list(p) for p in X],int)[s]; z=np.array([list(p) for p in Z],int)[s]
    fx=(A==x[:,0])&(B==x[:,1]); p=np.where(fx&(s<3),r,.5); y=rng.binomial(1,p)
    truth=(k[:3].sum()*r+k[3]*.5-k[:4].sum()*.5)/n
    ref="z" if j%2 else "x"; sg=1 if ref=="z" else -1
    try:
        fit=LTMLE({"x":plan("x",X),"z":plan("z",Z)},reference=ref,n_folds=1,random_state=1,simultaneous=False,outcome_learner=DummyClassifier(),pseudo_learner=DummyRegressor()).fit(pd.DataFrame(dict(S=s,A=A,B=B,Y=y)),treatment=["A","B"],baseline=["S"],outcome="Y",treatment_probabilities=np.full((n,2),.5))
    except Exception as e: return law,flat,"error "+type(e).__name__,0,0
    e,=[v for q,v in fit.estimates.items() if q.startswith("ate_")]
    if not e.supplies_inference: return law,flat,"withheld",0,0
    lo,hi=sorted(sg*np.array(e.ci)); miss=int(truth>hi)-int(truth<lo)
    return law,flat,"restored" if e._restored else "ordinary",int(miss>0),int(miss<0)
if __name__=="__main__":
    N=int(sys.argv[1]); t=collections.defaultdict(lambda:[0,0,0])
    with Pool(4) as q:
        for l,f,kind,a,b in q.imap_unordered(one,[(l,f,j+1000) for l in SIZES for f in (.04,.2,.5) for j in range(N)],chunksize=20):
            for w in(kind,"all"): v=t[l,f,w]; v[0]+=1; v[1]+=a; v[2]+=b
    for l in SIZES:
        for f in (.04,.2,.5):
            print(l,f," | ".join(f"{w}: {t[l,f,w][0]} over {t[l,f,w][1]} under {t[l,f,w][2]}" for w in sorted({x[2] for x in t if x[:2]==(l,f)})))
