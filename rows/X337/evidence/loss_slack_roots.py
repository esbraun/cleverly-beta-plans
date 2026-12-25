import sys,warnings; warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from cleverly.longitudinal import LTMLE,SurvivalCTMLE
from cleverly.longitudinal import hazard as h
kind,n,rate,T=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),3
top=[0.]; ol=h.loss_limit
def lim(i): cur.append(('S',i)); return i+S*abs(i)
def wl2(*a,**k):
    v=wl(*a,**k); cur.append(('L',v)); return v

wl=h.walk_loss
h.loss_limit=lim
h.walk_loss=wl2
out=[];tot=0
for seed in map(int,sys.argv[4].split(',')):
    rng=np.random.default_rng(seed); w=rng.normal(size=(n,3)); a=rng.binomial(1,expit(1.2*w[:,0]+.6*w[:,1]))
    hz=np.clip(rate*np.exp(.8*w[:,1]+.8*w[:,0]+.3*a),0,.8); Y=[];d=np.zeros(n,bool)
    for t in range(T): d=d|(rng.random(n)<hz); Y.append(d*1)
    f=pd.DataFrame(w,columns=["W1","W2","W3"]).assign(A=a,**{f"Y{t+1}":Y[t] for t in range(T)})
    lr={"logit":LogisticRegression(),"tree":DecisionTreeClassifier(max_depth=4,random_state=0),"w3":None}["tree" if "tree" in kind else "logit"]
    res=[]
    for S in (1e9,.1,.03,.01,1e-3,1e-11):
        cur=[]
        try:
            c=SurvivalCTMLE if "ctmle" in kind else LTMLE
            kw={} if "ctmle" in kind else dict(survival_model="hazard",n_folds=2)
            kw|=dict(targeting="one_step") if "one" in kind else {}
            r=c({"a1":1,"a0":0},reference="a0",outcome_learner=lr,horizons=[T],random_state=0,simultaneous=False,**({} if "ctmle" in kind else dict(treatment_learner=LogisticRegression())),**kw).fit(f,outcome=[f"Y{t+1}" for t in range(T)],treatment="A",baseline=["W1"] if "mis" in kind else ["W1","W2","W3"])
            res.append((np.array([e.psi for e in r.estimates.values()]),np.array([np.std(e.influence_curve)/n**.5 if getattr(e,"influence_curve",None) is not None else np.nan for e in r.estimates.values()]),all(x.hazard.converged for x in r.fits.values())))
            st=next(v for k,v in cur if k=='S'); ex=[round(v/st-1,4) for k,v in cur if k=='L']; print(seed,S,np.round(res[-1][0],4),'start',round(st,1),'excess max',max(ex),'last',ex[-3:],res[-1][2], r.fits[next(iter(r.fits))].hazard.n_iter)
        except Exception as e: res.append(None); err=repr(e)[:200]
    B=200000; q=np.random.default_rng(1).normal(size=(B,3))
    print('   truth',[round(float(np.mean(1-(1-np.clip(rate*np.exp(.8*q[:,1]+.8*q[:,0]+.3*k),0,.8))**T)),4) for k in (1,0)])
